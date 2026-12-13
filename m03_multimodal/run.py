"""Runner for m03. This file is complete.

    python -m m03_multimodal.run extract    # pick an image/PDF receipt
    python -m m03_multimodal.run cite       # ask a question about the hotel PDF
"""
import sys

from config import RECEIPTS_FILES, get_client
from m00_python.helpers import ask_choice, ask_text
from m03_multimodal.extract import ask_with_citations, extract_from_file


def extract(client):
    files = [p.name for p in sorted(RECEIPTS_FILES.iterdir())]
    while True:
        choice = ask_choice("Which file?", files + ["quit"])
        if choice is None or choice == "quit":
            return
        expense, problems = extract_from_file(client, RECEIPTS_FILES / choice)
        print("\nExtracted:", expense)
        print("Problems:", problems or "none", "\n")


def cite(client):
    question = ask_text("Question about the hotel folio "
                        "(try: 'Which charges are personal and not reimbursable?'): ")
    if question is None:
        return
    answer, citations = ask_with_citations(client, RECEIPTS_FILES / "r05_hotel_folio.pdf", question)
    print("\n" + answer)
    print("\nCitations:")
    for number, cite_info in enumerate(citations, start=1):
        print(f"  [{number}] {cite_info['location']}: {cite_info['cited_text']!r}")


def main():
    command = sys.argv[1] if len(sys.argv) > 1 else "extract"
    client = get_client()
    if command == "extract":
        extract(client)
    elif command == "cite":
        cite(client)
    else:
        print("usage: python -m m03_multimodal.run [extract|cite]")


if __name__ == "__main__":
    main()
