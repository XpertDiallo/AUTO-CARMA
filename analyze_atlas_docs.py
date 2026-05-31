from __future__ import annotations

import json
import re
import zipfile
from collections import Counter
from pathlib import Path

from docx import Document
from PIL import Image, ImageDraw, ImageFont
from pypdf import PdfReader


PDF_PATH = Path(
    r"C:\Users\Lenovo\Desktop\NOUVEAU BUREAU_SAZ ordi\Atlas Formation\Appli Mobile formation Atlas_Automobile souscription.pdf"
)
DOCX_PATH = Path(
    r"C:\Users\Lenovo\Desktop\NOUVEAU BUREAU_SAZ ordi\Atlas Formation\Partager 5 Atlas Automobile souscription.docx"
)
OUT_PATH = Path("atlas_docs_extraction.md")
ASSET_DIR = Path("extracted_assets")


def clean(text: str) -> str:
    text = text.replace("\xa0", " ")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def pdf_summary(path: Path) -> dict:
    reader = PdfReader(str(path))
    pages = []
    for index, page in enumerate(reader.pages, start=1):
        raw = page.extract_text() or ""
        text = clean(raw)
        pages.append(
            {
                "page": index,
                "chars": len(text),
                "lines": [line.strip() for line in text.splitlines() if line.strip()],
                "size": {
                    "width": float(page.mediabox.width),
                    "height": float(page.mediabox.height),
                },
            }
        )
    return {"page_count": len(reader.pages), "pages": pages}


def extract_pdf_images(path: Path) -> list[dict]:
    reader = PdfReader(str(path))
    out_dir = ASSET_DIR / "pdf_images"
    out_dir.mkdir(parents=True, exist_ok=True)
    extracted = []
    for page_index, page in enumerate(reader.pages, start=1):
        for image_index, image in enumerate(page.images, start=1):
            suffix = Path(image.name).suffix or ".bin"
            out_path = out_dir / f"page_{page_index:03d}_image_{image_index:02d}{suffix}"
            out_path.write_bytes(image.data)
            try:
                with Image.open(out_path) as im:
                    width, height = im.size
            except Exception:
                width = height = None
            extracted.append(
                {
                    "page": page_index,
                    "image": image_index,
                    "path": str(out_path),
                    "width": width,
                    "height": height,
                    "bytes": out_path.stat().st_size,
                }
            )
    return extracted


def docx_summary(path: Path) -> dict:
    doc = Document(str(path))
    paragraphs = []
    styles = Counter()
    for para in doc.paragraphs:
        text = clean(para.text)
        if not text:
            continue
        style = para.style.name if para.style else ""
        styles[style] += 1
        paragraphs.append({"style": style, "text": text})

    tables = []
    for table_index, table in enumerate(doc.tables, start=1):
        rows = []
        for row in table.rows:
            cells = [clean(cell.text) for cell in row.cells]
            if any(cells):
                rows.append(cells)
        tables.append({"table": table_index, "rows": rows})

    media = []
    media_dir = ASSET_DIR / "docx_media"
    media_dir.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(path) as zf:
        for name in zf.namelist():
            if name.startswith("word/media/"):
                data = zf.read(name)
                out_path = media_dir / Path(name).name
                out_path.write_bytes(data)
                try:
                    with Image.open(out_path) as im:
                        width, height = im.size
                except Exception:
                    width = height = None
                media.append(
                    {
                        "path": name,
                        "extracted_path": str(out_path),
                        "bytes": len(data),
                        "width": width,
                        "height": height,
                    }
                )

    return {
        "paragraph_count": len(paragraphs),
        "paragraphs": paragraphs,
        "styles": dict(styles),
        "table_count": len(tables),
        "tables": tables,
        "media": media,
    }


def make_contact_sheets(images: list[dict], prefix: str, columns: int = 4, max_items_per_sheet: int = 24) -> list[str]:
    sheet_dir = ASSET_DIR / "contact_sheets"
    sheet_dir.mkdir(parents=True, exist_ok=True)
    outputs = []
    font = ImageFont.load_default()
    for sheet_index, start in enumerate(range(0, len(images), max_items_per_sheet), start=1):
        chunk = images[start : start + max_items_per_sheet]
        thumb_w, thumb_h = 220, 390
        label_h = 24
        rows = (len(chunk) + columns - 1) // columns
        sheet = Image.new("RGB", (columns * thumb_w, rows * (thumb_h + label_h)), "white")
        draw = ImageDraw.Draw(sheet)
        for local_index, item in enumerate(chunk):
            x = (local_index % columns) * thumb_w
            y = (local_index // columns) * (thumb_h + label_h)
            try:
                with Image.open(item["path"] if "path" in item else item["extracted_path"]) as im:
                    im = im.convert("RGB")
                    im.thumbnail((thumb_w - 10, thumb_h - 10))
                    px = x + (thumb_w - im.width) // 2
                    py = y + label_h + (thumb_h - im.height) // 2
                    sheet.paste(im, (px, py))
            except Exception:
                pass
            label = item.get("label") or f"p{item.get('page', '?')} #{item.get('image', '?')}"
            draw.text((x + 6, y + 6), label[:34], fill="black", font=font)
        out_path = sheet_dir / f"{prefix}_{sheet_index:02d}.jpg"
        sheet.save(out_path, quality=88)
        outputs.append(str(out_path.resolve()))
    return outputs


def write_report(pdf: dict, docx: dict) -> None:
    lines = []
    lines.append("# Extraction Atlas Automobile")
    lines.append("")
    lines.append(f"## PDF: {PDF_PATH.name}")
    lines.append(f"- Pages: {pdf['page_count']}")
    for page in pdf["pages"]:
        lines.append("")
        lines.append(
            f"### Page {page['page']} ({page['size']['width']:.0f} x {page['size']['height']:.0f}, {page['chars']} caracteres)"
        )
        for line in page["lines"][:160]:
            lines.append(f"- {line}")
        if len(page["lines"]) > 160:
            lines.append(f"- ... {len(page['lines']) - 160} lignes supplementaires")

    lines.append("")
    lines.append(f"## DOCX: {DOCX_PATH.name}")
    lines.append(f"- Paragraphes: {docx['paragraph_count']}")
    lines.append(f"- Tables: {docx['table_count']}")
    lines.append(f"- Images/media: {len(docx['media'])}")
    lines.append("")
    lines.append("### Styles detectes")
    for name, count in sorted(docx["styles"].items(), key=lambda x: (-x[1], x[0])):
        lines.append(f"- {name}: {count}")

    lines.append("")
    lines.append("### Paragraphes")
    for para in docx["paragraphs"][:220]:
        lines.append(f"- [{para['style']}] {para['text']}")
    if len(docx["paragraphs"]) > 220:
        lines.append(f"- ... {len(docx['paragraphs']) - 220} paragraphes supplementaires")

    lines.append("")
    lines.append("### Tables")
    for table in docx["tables"]:
        lines.append("")
        lines.append(f"#### Table {table['table']}")
        for row in table["rows"][:80]:
            lines.append("- " + " | ".join(row))
            if len(table["rows"]) > 80:
                lines.append(f"- ... {len(table['rows']) - 80} lignes supplementaires")
                break

    lines.append("")
    lines.append("### Media")
    for item in docx["media"]:
        lines.append(f"- {item['path']} ({item['bytes']} bytes)")

    OUT_PATH.write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    ASSET_DIR.mkdir(exist_ok=True)
    pdf = pdf_summary(PDF_PATH)
    pdf_images = extract_pdf_images(PDF_PATH)
    docx = docx_summary(DOCX_PATH)
    pdf_sheet_images = [
        {**item, "label": f"PDF page {item['page']}"} for item in pdf_images if item["width"] and item["height"]
    ]
    docx_sheet_images = [
        {**item, "path": item["extracted_path"], "label": Path(item["extracted_path"]).name}
        for item in docx["media"]
        if item["width"] and item["height"]
    ]
    pdf_sheets = make_contact_sheets(pdf_sheet_images, "pdf_pages", columns=4, max_items_per_sheet=20)
    docx_sheets = make_contact_sheets(docx_sheet_images, "docx_media", columns=4, max_items_per_sheet=20)
    write_report(pdf, docx)
    print(
        json.dumps(
            {
                "pdf_pages": pdf["page_count"],
                "pdf_page_chars": [p["chars"] for p in pdf["pages"]],
                "pdf_images": len(pdf_images),
                "pdf_sheets": pdf_sheets,
                "docx_paragraphs": docx["paragraph_count"],
                "docx_tables": docx["table_count"],
                "docx_media": len(docx["media"]),
                "docx_sheets": docx_sheets,
                "report": str(OUT_PATH.resolve()),
            },
            ensure_ascii=False,
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
