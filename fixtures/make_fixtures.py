"""Draws the image and PDF receipts used in m03 (multimodal) and m04 (batch).

This file is COMPLETE. Run it once after installing requirements:
    python fixtures/make_fixtures.py

It reads the .txt receipts in fixtures/receipts_text/ and writes:
    fixtures/receipts_files/r01_coffee.png        (clean photo-like receipt)
    fixtures/receipts_files/r02_taxi_eur.jpg      (JPEG, so you must get media_type right)
    fixtures/receipts_files/r06_parking_messy.png (slightly rotated, like a phone photo)
    fixtures/receipts_files/r05_hotel_folio.pdf   (2-page PDF: folio + a terms page)
"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
TEXT_DIR = HERE / "receipts_text"
OUT_DIR = HERE / "receipts_files"


def draw_text_page(text, width=620, font_size=20, rotate=0):
    """Render monospace-ish text onto a white image, like a printed receipt."""
    font = ImageFont.load_default(size=font_size)
    lines = text.splitlines()
    line_height = font_size + 8
    height = 60 + line_height * len(lines)
    image = Image.new("RGB", (width, height), "white")
    draw = ImageDraw.Draw(image)
    y = 30
    for line in lines:
        draw.text((30, y), line, fill="black", font=font)
        y += line_height
    if rotate:
        image = image.rotate(rotate, expand=True, fillcolor=(235, 235, 230))
    return image


def main():
    OUT_DIR.mkdir(exist_ok=True)

    coffee = (TEXT_DIR / "r01_coffee.txt").read_text(encoding="utf-8")
    draw_text_page(coffee).save(OUT_DIR / "r01_coffee.png")

    taxi = (TEXT_DIR / "r02_taxi_eur.txt").read_text(encoding="utf-8")
    draw_text_page(taxi).save(OUT_DIR / "r02_taxi_eur.jpg", quality=85)

    parking = (TEXT_DIR / "r06_parking_messy.txt").read_text(encoding="utf-8")
    draw_text_page(parking, rotate=4).save(OUT_DIR / "r06_parking_messy.png")

    hotel = (TEXT_DIR / "r05_hotel_gbp.txt").read_text(encoding="utf-8")
    terms = (
        "TERMS AND CONDITIONS\n\n"
        "Check-out time is 11:00.\n"
        "Late check-out may incur a charge of 50% of the room rate.\n"
        "The hotel is not responsible for valuables left in rooms.\n"
        "VAT registration number GB 123 4567 89.\n"
        "This folio is your tax invoice. Please retain it."
    )
    page1 = draw_text_page(hotel, width=800)
    page2 = draw_text_page(terms, width=800)
    page1.save(OUT_DIR / "r05_hotel_folio.pdf", save_all=True, append_images=[page2])

    for path in sorted(OUT_DIR.iterdir()):
        print("wrote", path.relative_to(HERE.parent))


if __name__ == "__main__":
    main()
