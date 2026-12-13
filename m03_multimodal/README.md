# m03: Multimodal (images and PDFs)

**Goal:** the same expense extraction as before, but from a PNG, a JPEG and a
PDF. Then get answers about a PDF with **citations** that point at the page.

**Builds on:**
- m01: `get_text`, `validate_expense`
- m02: `expense_input_schema`, `structured_system_prompt`

**You edit:** `blocks.py` (pure, no API calls), then `extract.py`.

## Acceptance checks

1. `python -m m03_multimodal.run extract`:
   - `r01_coffee.png` → `total 10.54 USD`
   - `r02_taxi_eur.jpg` → `56.0 EUR`. **Check that you sent `image/jpeg`**, not png.
   - `r06_parking_messy.png` (rotated a little) → `75.0 USD`, category `ground_transport`
   - `r05_hotel_folio.pdf` → `606.5 GBP`, lodging, and notes that mention the minibar
2. In the INFO log, compare `in=` tokens for `r01_coffee.png` with the same
   receipt as text in m01. Write the two numbers down; you'll need them in m08.
3. `python -m m03_multimodal.run cite`: the answer names the minibar, and at
   least one citation is a page location with the minibar line as `cited_text`.
   Look up in the citations docs whether `end_page_number` is inclusive or
   exclusive, and explain the numbers you got.
4. Change `guess_media_type` to say `image/png` for `.jpg` for a moment.
   Read the 400 error, then change it back.

## Exam concepts checklist

- [ ] Image sources: `base64`, `url`, `file` (Files API). Know when to use each
- [ ] Supported image types; `media_type` must match the bytes
- [ ] Put images and documents **before** the text instruction
- [ ] PDFs are `document` blocks (`application/pdf`); each page is seen as text **and** an image
- [ ] Images cost tokens (about width×height/750); big images are scaled down
- [ ] Citations: `citations: {"enabled": true}` on **every** document in the request (all or none)
- [ ] Citation location types: `page_location` (PDF), `char_location` (text), `content_block_location`
- [ ] Citations + `output_config.format` = 400
- [ ] Limits: request size (32 MB) and PDF page count; Files API for re-use

## Self-check questions

1. Why a `document` block for the policy text, not a `text` block?
2. A user uploads a 40 MB scanned PDF. What happens, and what are two ways to handle it?
3. Your extraction answer must be JSON *and* you want citations. Why can't you have both in one call, and what would you do instead?
4. What's the cheapest way to send the same 20-page PDF in 50 separate requests?

## Docs

- Vision: https://platform.claude.com/docs/en/build-with-claude/vision
- PDF support: https://platform.claude.com/docs/en/build-with-claude/pdf-support
- Citations: https://platform.claude.com/docs/en/build-with-claude/citations
- Files API: https://platform.claude.com/docs/en/build-with-claude/files
