"""Runner for m04. This file is complete.

    python -m m04_batch.run preview    # build requests, print them. FREE, no API call
    python -m m04_batch.run submit     # create the batch (asks first; costs money)
    python -m m04_batch.run status     # check the saved batch
    python -m m04_batch.run wait       # poll until it ends
    python -m m04_batch.run results    # print the report
"""
import json
import sys

from config import get_client
from m00_python.helpers import ask_yes_no, read_json, write_json
from m04_batch.batch import (
    LAST_BATCH_FILE, BATCH_DIR, build_all_requests, collect_results, get_status,
    list_receipts, report, submit_batch, wait_until_done,
)


def load_saved():
    saved = read_json(LAST_BATCH_FILE)
    if not saved:
        print("No saved batch. Run: python -m m04_batch.run submit")
    return saved


def main():
    command = sys.argv[1] if len(sys.argv) > 1 else "preview"

    if command == "preview":
        requests, id_to_path = build_all_requests(list_receipts())
        print(f"{len(requests)} requests")
        for req in requests:
            content = req["params"]["messages"][0]["content"]
            kinds = [block["type"] for block in content]
            print(f"  {req['custom_id']:28} blocks={kinds}")
        print("\nFirst request (data shortened):")
        first = json.dumps(requests[0], indent=2)
        print(first[:1500] + ("\n..." if len(first) > 1500 else ""))
        return

    if command == "submit":
        requests, id_to_path = build_all_requests(list_receipts())
        if not ask_yes_no(f"Submit a batch of {len(requests)} requests (billed at 50%)?"):
            return
        batch_id = submit_batch(get_client(), requests, id_to_path)
        print("submitted", batch_id)
        return

    saved = load_saved()
    if not saved:
        return
    client = get_client()

    if command == "status":
        print(get_status(client, saved["batch_id"]))
    elif command == "wait":
        print(wait_until_done(client, saved["batch_id"]))
    elif command == "results":
        rows = collect_results(client, saved["batch_id"])
        write_json(BATCH_DIR / "results.json", rows)
        for line in report(rows, saved["id_to_path"]):
            print(line)
    else:
        print(__doc__)


if __name__ == "__main__":
    main()
