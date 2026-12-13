"""System prompt with the policy, cached."""
from datetime import datetime

from config import POLICY_FILE

BASE = (
    "You are an expense assistant. Use lookup_policy before making policy claims and "
    "convert_currency for currency math. Only record expenses the user asks you to record. "
    "Save stable user preferences (home currency, cost center) to memory."
)


def build_system():
    policy = POLICY_FILE.read_text(encoding="utf-8")
    return [
        {"type": "text", "text": BASE},
        {"type": "text", "text": f"Current time: {datetime.now():%Y-%m-%d %H:%M:%S}"},
        {"type": "text", "text": f"<policy>\n{policy}\n</policy>",
         "cache_control": {"type": "ephemeral"}},
    ]


def cache_numbers(response):
    usage = response.usage
    return {
        "input": usage.input_tokens,
        "cache_write": getattr(usage, "cache_creation_input_tokens", 0) or 0,
        "cache_read": getattr(usage, "cache_read_input_tokens", 0) or 0,
    }
