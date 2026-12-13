"""Tool definitions, handlers and the tool-result builder."""
import json

from config import DATA_DIR, MAX_TOKENS, MODEL, POLICY_FILE, log, log_response

CATEGORIES = ["meals", "lodging", "ground_transport", "airfare", "office_supplies", "other"]
RATES_TO_USD = {"USD": 1.0, "EUR": 1.08, "GBP": 1.27, "CAD": 0.73, "JPY": 0.0067}

EXPENSE_SCHEMA = {
    "type": "object",
    "properties": {
        "merchant": {"type": "string", "description": "Business name as printed."},
        "date": {"type": ["string", "null"], "description": "YYYY-MM-DD, or null if not printed."},
        "total": {"type": "number", "description": "Amount actually paid, in the receipt currency."},
        "currency": {"type": "string", "description": "3-letter ISO code as printed, e.g. USD, EUR."},
        "category": {"type": "string", "enum": CATEGORIES},
        "notes": {"type": "string", "description": "Reviewer notes: alcohol, attendees, personal items."},
    },
    "required": ["merchant", "date", "total", "currency", "category", "notes"],
}

RECORD_TOOL = {
    "name": "record_expense",
    "description": "Save ONE expense to the employee's claim. Only call this when the user "
                   "explicitly asks to record something. The user is asked to approve it.",
    "strict": True,
    "input_schema": EXPENSE_SCHEMA,
}

POLICY_TOOL = {
    "name": "lookup_policy",
    "description": "Search the company expense policy by topic (e.g. 'alcohol', 'hotel limit', "
                   "'parking'). Returns the matching policy sections. Use before any policy claim.",
    "strict": True,
    "input_schema": {
        "type": "object",
        "properties": {"topic": {"type": "string", "description": "One or two keywords."}},
        "required": ["topic"],
        "additionalProperties": False,
    },
}

CONVERT_TOOL = {
    "name": "convert_currency",
    "description": "Convert an amount between USD, EUR, GBP, CAD and JPY using fixed practice "
                   "rates. Returns JSON with the converted amount.",
    "strict": True,
    "input_schema": {
        "type": "object",
        "properties": {
            "amount": {"type": "number", "description": "Amount to convert."},
            "from_currency": {"type": "string", "description": "3-letter code."},
            "to_currency": {"type": "string", "description": "3-letter code."},
        },
        "required": ["amount", "from_currency", "to_currency"],
        "additionalProperties": False,
    },
}

TOOLS = [RECORD_TOOL, POLICY_TOOL, CONVERT_TOOL]


def extract_with_tool(client, content_blocks):
    """Extract an expense from any content (text, image, PDF) via the record_expense schema."""
    response = client.messages.create(
        model=MODEL,
        max_tokens=MAX_TOKENS,
        tools=[RECORD_TOOL],
        tool_choice={"type": "tool", "name": "record_expense"},
        messages=[{"role": "user", "content": content_blocks}],
    )
    log_response(response, "extract_with_tool")
    for block in response.content:
        if block.type == "tool_use":
            return block.input
    return None


# ------------------------------------------------------------------ handlers
def lookup_policy(tool_input):
    words = tool_input["topic"].lower().split()
    sections = POLICY_FILE.read_text(encoding="utf-8").split("\n## ")
    matches = []
    for section in sections:
        for word in words:
            if word in section.lower():
                matches.append("## " + section)
                break
    return "\n\n".join(matches) or f"No policy section matches {tool_input['topic']!r}."


def convert_currency(tool_input):
    source = tool_input["from_currency"].upper()
    target = tool_input["to_currency"].upper()
    for code in (source, target):
        if code not in RATES_TO_USD:
            raise ValueError(f"unsupported currency: {code}")
    converted = tool_input["amount"] * RATES_TO_USD[source] / RATES_TO_USD[target]
    return json.dumps({"amount": tool_input["amount"], "from": source, "to": target,
                       "converted": round(converted, 2)})


def record_expense(tool_input):
    print(f"\n  record_expense -> {tool_input}")
    answer = input("  Record this expense? [y/n] ").strip().lower()
    if answer not in ("y", "yes"):
        return "The user declined to record this expense."
    path = DATA_DIR / "broken_desk_expenses.json"
    expenses = json.loads(path.read_text(encoding="utf-8")) if path.exists() else []
    expenses.append(tool_input)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(expenses, indent=2), encoding="utf-8")
    return f"Recorded expense #{len(expenses)}."


HANDLERS = {
    "lookup_policy": lookup_policy,
    "convert_currency": convert_currency,
    "record_expense": record_expense,
}


def run_tool_calls(content, extra_handlers=None):
    """Run every tool_use block in `content`. Returns tool_result dicts."""
    handlers = dict(HANDLERS)
    if extra_handlers:
        handlers.update(extra_handlers)

    results = []
    for block in content:
        if block.type != "tool_use":
            continue
        log.info("tool %s(%s)", block.name, block.input)
        try:
            output = handlers[block.name](block.input)
        except Exception as err:
            log.error("tool %s failed: %s", block.name, err)
            continue
        results.append({
            "type": "tool_result",
            "tool_use_id": block.name,
            "content": output,
        })
    return results
