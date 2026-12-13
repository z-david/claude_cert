"""Batch extraction of every receipt."""
import json
import time

from config import BATCH_DIR, MAX_TOKENS, MODEL, log
from m09_debug.broken_desk.files import file_blocks
from m09_debug.broken_desk.prompts import SYSTEM
from m09_debug.broken_desk.tools import EXPENSE_SCHEMA

STATE_FILE = BATCH_DIR / "broken_desk_batch.json"


def build_requests(paths):
    requests = []
    for number, path in enumerate(paths):
        requests.append({
            "custom_id": f"receipt_{number}",
            "params": {
                "model": MODEL,
                "max_tokens": MAX_TOKENS,
                "system": SYSTEM,
                "messages": [{"role": "user", "content": file_blocks(path)}],
                "output_config": {"format": {"type": "json_schema", "schema": EXPENSE_SCHEMA}},
            },
        })
    return requests


def submit(client, paths):
    batch = client.messages.batches.create(requests=build_requests(paths))
    BATCH_DIR.mkdir(parents=True, exist_ok=True)
    STATE_FILE.write_text(json.dumps({"batch_id": batch.id, "paths": [str(p) for p in paths]}),
                          encoding="utf-8")
    log.info("submitted batch %s with %d requests", batch.id, len(paths))
    return batch.id


def wait(client, batch_id, every_seconds=30):
    while True:
        batch = client.messages.batches.retrieve(batch_id)
        log.info("batch %s: %s %s", batch_id, batch.processing_status, batch.request_counts)
        if batch.processing_status == "ended":
            return
        time.sleep(every_seconds)


def collect(client):
    state = json.loads(STATE_FILE.read_text(encoding="utf-8"))
    results = list(client.messages.batches.results(state["batch_id"]))
    log.debug("result order from the API: %s", [r.custom_id for r in results])

    rows = []
    for path, result in zip(state["paths"], results):
        if result.result.type != "succeeded":
            rows.append({"file": path, "status": result.result.type})
            continue
        text = "".join(b.text for b in result.result.message.content if b.type == "text")
        rows.append({"file": path, "status": "succeeded", "expense": json.loads(text)})
    return rows
