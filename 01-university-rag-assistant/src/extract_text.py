import argparse
import json
from pathlib import Path

from pypdf import PdfReader


PROJECT_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_INPUT = PROJECT_ROOT / "data" / "raw" / "university_handbook.pdf"
DEFAULT_OUTPUT = PROJECT_ROOT / "data" / "processed" / "chunks.json"


def extract_pdf_pages(file_path: str | Path) -> list[dict]:
    pdf_path = Path(file_path)
    pages_data = []

    try:
        reader = PdfReader(str(pdf_path))
        for page_number, page in enumerate(reader.pages, start=1):
            clean_text = (page.extract_text() or "").strip()
            if len(clean_text) < 50:
                print(
                    f"تحذير: الصفحة {page_number} قصيرة جدًا "
                    f"({len(clean_text)} حرف)."
                )
            if clean_text:
                pages_data.append(
                    {
                        "source": pdf_path.name,
                        "page": page_number,
                        "text": clean_text,
                    }
                )
    except FileNotFoundError:
        print(f"خطأ: لم يتم العثور على الملف '{pdf_path}'")
    except Exception as error:
        print(f"حدث خطأ غير متوقع: {error}")

    return pages_data


def chunk_text(text: str, chunk_size: int = 500, overlap: int = 80) -> list[str]:
    if chunk_size <= 0:
        raise ValueError("chunk_size يجب أن يكون أكبر من صفر")
    if overlap < 0 or overlap >= chunk_size:
        raise ValueError("overlap يجب أن يكون غير سالب وأصغر من chunk_size")

    chunks = []
    start = 0
    while start < len(text):
        end = start + chunk_size
        piece = text[start:end].strip()
        if piece:
            chunks.append(piece)
        if end >= len(text):
            break
        start = end - overlap
    return chunks


def build_chunks(
    pages: list[dict],
    chunk_size: int = 500,
    overlap: int = 80,
) -> list[dict]:
    all_chunks = []
    for page_item in pages:
        pieces = chunk_text(page_item["text"], chunk_size, overlap)
        for index, piece in enumerate(pieces, start=1):
            all_chunks.append(
                {
                    "chunk_id": f"p{page_item['page']}_c{index}",
                    "source": page_item["source"],
                    "page": page_item["page"],
                    "text": piece,
                }
            )
    return all_chunks


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="استخراج نص PDF وتقسيمه إلى مقاطع JSON"
    )
    parser.add_argument(
        "--input",
        type=Path,
        default=DEFAULT_INPUT,
        help="مسار ملف PDF",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=DEFAULT_OUTPUT,
        help="مسار ملف JSON الناتج",
    )
    parser.add_argument("--chunk-size", type=int, default=500)
    parser.add_argument("--overlap", type=int, default=80)
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    pages = extract_pdf_pages(args.input)
    chunks = build_chunks(pages, args.chunk_size, args.overlap)

    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("w", encoding="utf-8") as output_file:
        json.dump(chunks, output_file, ensure_ascii=False, indent=2)

    print(
        f"تم استخراج {len(pages)} صفحات وتقسيمها إلى "
        f"{len(chunks)} مقطع في {args.output}"
    )


if __name__ == "__main__":
    main()
