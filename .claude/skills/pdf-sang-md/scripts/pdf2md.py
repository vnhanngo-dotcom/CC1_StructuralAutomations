"""Đổi PDF sang Markdown, từng trang một, chạy hoàn toàn trên máy.

Trang chỉ có chữ dùng MarkItDown. Trang có bảng kẻ đường dùng pdfplumber, vì
MarkItDown tách rời các cột. Trang không có bảng kẻ mà MarkItDown tự dựng bảng
(thường là trang công thức) thì lấy chữ theo dòng bằng pdfplumber.

Mỗi trang có dấu "<!-- Trang N -->" để truy ngược về bản gốc. Trang không lấy được
chữ đáng tin (trang quét ảnh, font tiếng Việt cũ, ký tự không giải mã được) được
đánh dấu để đọc bằng ảnh.
"""

import argparse
import collections
import io
import re
import sys
from pathlib import Path

import pdfplumber
import pypdfium2 as pdfium
from markitdown import MarkItDown, StreamInfo

MIN_CHARS = 20
# Gộp các đường kẻ cách nhau dưới 6 pt (viền đôi), nếu không bảng sinh cột rỗng và lệch số.
TABLE_SETTINGS = {"snap_tolerance": 6, "join_tolerance": 6}
OLD_VN_FONT = re.compile(r"(\.Vn|VNI[-_])", re.IGNORECASE)
# Ký tự vùng riêng (font Symbol), trừ các dấu đầu dòng hay gặp.
BULLETS = "".join(map(chr, (0xF02D, 0xF0A7, 0xF0B7, 0xF0D8, 0xF0FC)))
PRIVATE_GLYPH = re.compile(f"(?![{BULLETS}])[{chr(0xE000)}-{chr(0xF8FF)}]")

# Font Symbol lưu ký tự ở vùng riêng 0xF000 + mã. Bảng đổi về Unicode theo bộ mã Symbol.
SYMBOL = dict(zip("ABCDEFGHIJKLMNOPQRSTUVWXYZ", "ΑΒΧΔΕΦΓΗΙϑΚΛΜΝΟΠΘΡΣΤΥςΩΞΨΖ"))
SYMBOL.update(zip("abcdefghijklmnopqrstuvwxyz", "αβχδεφγηιϕκλμνοπθρστυϖωξψζ"))
SYMBOL.update({char: char for char in " !#%&()+,./0123456789:;<=>[]{}"})
SYMBOL.update({"-": "−", "*": "∗", "|": "∣", "~": "∼", "^": "⊥"})
SYMBOL.update(zip(map(chr, (0xA2, 0xA3, 0xA5, 0xAE, 0xB0, 0xB1, 0xB2, 0xB3, 0xB4, 0xB5, 0xB6, 0xB7,
                            0xB8, 0xB9, 0xBA, 0xBB, 0xCE, 0xD1, 0xD5, 0xD6, 0xD7, 0xDE, 0xE5, 0xF2)),
                  "′≤∞→°±″≥×∝∂•÷≠≡≈∈∇∏√⋅⇒∑∫"))


def parse_pages(spec, total):
    """'1-3,7' -> [1, 2, 3, 7]. Bỏ trống nghĩa là mọi trang."""
    if not spec:
        return list(range(1, total + 1))
    pages = set()
    for part in spec.split(","):
        match = re.fullmatch(r"\s*(\d+)\s*(?:-\s*(\d+)\s*)?", part)
        if not match:
            raise ValueError(f"Khoảng trang không hợp lệ: {part!r}")
        first = int(match.group(1))
        last = int(match.group(2) or first)
        if not 1 <= first <= last <= total:
            raise ValueError(f"Khoảng trang {part!r} nằm ngoài 1-{total}")
        pages.update(range(first, last + 1))
    return sorted(pages)


def single_page_pdf(source, index):
    part = pdfium.PdfDocument.new()
    try:
        part.import_pages(source, [index])
        buffer = io.BytesIO()
        part.save(buffer)
    finally:
        part.close()
    buffer.seek(0)
    return buffer


def find_data_tables(page):
    """Bảng có đường kẻ, từ 2 hàng và 2 cột trở lên. Khung một ô không tính."""
    found = []
    for table in page.find_tables(TABLE_SETTINGS):
        rows = table.extract(y_tolerance=5)
        used = [i for i in range(len(rows[0])) if any(row[i] for row in rows)]
        rows = [[row[i] for i in used] for row in rows]
        if len(rows) >= 2 and len(rows[0]) >= 2 and any(cell for row in rows for cell in row):
            found.append((table.bbox, rows))
    return sorted(found, key=lambda item: (item[0][1], item[0][0]))


def markdown_table(rows):
    def line(row):
        cells = (" ".join((cell or "").split()).replace("|", "\\|") for cell in row)
        return "| " + " | ".join(cells) + " |"

    separator = "|" + " --- |" * len(rows[0])
    return "\n".join([line(rows[0]), separator, *map(line, rows[1:])])


def page_with_tables(page, tables):
    """Ghép chữ ngoài bảng và các bảng theo thứ tự từ trên xuống."""

    def in_table(char):
        x = (char["x0"] + char["x1"]) / 2
        y = (char["top"] + char["bottom"]) / 2
        return any(x0 <= x <= x1 and top <= y <= bottom for (x0, top, x1, bottom), _ in tables)

    def text_between(low, high):
        band = page.filter(
            lambda obj: obj.get("object_type") == "char"
            and low <= obj["top"] < high
            and not in_table(obj)
        )
        return (band.extract_text(y_tolerance=5) or "").strip()

    parts, low = [], float("-inf")
    for bbox, rows in tables:
        parts.append(text_between(low, bbox[1]))
        parts.append(markdown_table(rows))
        low = bbox[1]
    parts.append(text_between(low, float("inf")))
    return "\n\n".join(part for part in parts if part)


def symbol_map(page):
    """Bảng đổi cho các ký tự vùng riêng mà trên trang này chỉ font Symbol dùng."""
    symbol, other = set(), set()
    for char in page.chars:
        text = char.get("text", "")
        if len(text) == 1 and 0xF020 <= ord(text) <= 0xF0FF:
            name = char.get("fontname", "").split("+")[-1].lower()
            (symbol if name.startswith("symbol") else other).add(ord(text))
    return {code: SYMBOL[chr(code - 0xF000)] for code in symbol - other
            if chr(code - 0xF000) in SYMBOL}


def missing_text(page, text):
    """Chữ đầy đủ của trang nếu bản ghép bảng làm mất trên 1% chữ và số, ngược lại None."""
    full = (page.extract_text(y_tolerance=5) or "").strip()

    def count(value):
        return collections.Counter(c for c in value if c.isalnum())

    source = count(full)
    lost = sum((source - count(text)).values())
    return full if lost > max(5, sum(source.values()) // 100) else None


def inspect_page(page, text):
    """Trả về lý do phải đọc ảnh (danh sách rỗng nếu không cần)."""
    reasons = []
    visible = len(re.sub(r"\s", "", text))
    if visible < MIN_CHARS and (page.images or page.curves or page.rects or visible):
        reasons.append("gần như không có chữ (trang quét, hình hoặc bản vẽ)")
    if "(cid:" in text or chr(0xFFFD) in text:
        reasons.append("có ký tự không giải mã được")
    if PRIVATE_GLYPH.search(text):
        reasons.append("có công thức hoặc ký hiệu không giải mã được")
    if any(OLD_VN_FONT.search(char.get("fontname", "")) for char in page.chars):
        reasons.append("dùng font tiếng Việt cũ (TCVN3 hoặc VNI), chữ trích ra bị sai mã")
    return reasons


def render_page(source, index, folder, stem, dpi):
    folder.mkdir(parents=True, exist_ok=True)
    target = folder / f"{stem}_trang{index + 1:03d}.png"
    source[index].render(scale=dpi / 72).to_pil().save(target)
    return target


def ranges(numbers):
    """[1, 2, 3, 7] -> '1-3, 7'."""
    groups = []
    for number in numbers:
        if groups and number == groups[-1][1] + 1:
            groups[-1][1] = number
        else:
            groups.append([number, number])
    return ", ".join(str(a) if a == b else f"{a}-{b}" for a, b in groups)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")

    parser = argparse.ArgumentParser(description="Đổi PDF sang Markdown (chạy trên máy).")
    parser.add_argument("pdf", type=Path)
    parser.add_argument("-o", "--output", type=Path, help="file .md đầu ra (mặc định cạnh file PDF)")
    parser.add_argument("--pages", help="ví dụ 1-5,8")
    parser.add_argument("--force", action="store_true", help="ghi đè file .md đã có")
    parser.add_argument("--render", type=Path, metavar="THU_MUC",
                        help="xuất ảnh PNG của các trang cần đọc ảnh")
    parser.add_argument("--render-tables", action="store_true",
                        help="dùng với --render: xuất cả trang có bảng")
    parser.add_argument("--dpi", type=int, default=150)
    args = parser.parse_args()

    if not args.pdf.is_file():
        parser.error(f"Không thấy file: {args.pdf}")
    output = args.output or args.pdf.with_suffix(".md")
    if output.resolve() == args.pdf.resolve():
        parser.error("File đầu ra trùng file PDF đầu vào")
    if output.exists() and not args.force:
        parser.error(f"Đã có {output}. Thêm --force nếu muốn ghi đè, hoặc chọn -o khác")

    try:
        source = pdfium.PdfDocument(args.pdf)
        total = len(source)
        plumber = pdfplumber.open(args.pdf)
    except Exception as error:
        print(f"Không mở được PDF (hỏng hoặc có mật khẩu): {error}", file=sys.stderr)
        return 2

    try:
        pages = parse_pages(args.pages, total)
    except ValueError as error:
        parser.error(str(error))

    converter = MarkItDown(enable_plugins=False)
    chunks = [f"<!-- Nguồn: {args.pdf.name} | {total} trang -->"]
    need_image, with_tables, unruled, failed, images = {}, [], [], [], []

    with plumber:
        for number in pages:
            index = number - 1
            chunks.append(f"<!-- Trang {number} -->")
            try:
                stream = single_page_pdf(source, index)
                text = converter.convert_stream(
                    stream, stream_info=StreamInfo(extension=".pdf")
                ).markdown.replace("\f", "").strip()
                page = plumber.pages[index]
                tables = find_data_tables(page)
                full = None
                if tables:
                    text = page_with_tables(page, tables)
                    full = missing_text(page, text)
                elif re.search(r"^\|.*\|\s*$", text, re.MULTILINE):
                    text = (page.extract_text(y_tolerance=5) or "").strip()
                    unruled.append(number)
                symbols = symbol_map(page)
                text = text.translate(symbols)
                reasons = inspect_page(page, text)
                if full:
                    reasons.append("bảng trích bị thiếu chữ, đã kèm chữ đầy đủ của trang bên dưới")
                    gap = chr(10) * 2
                    text += gap + "**Chữ đầy đủ của trang (để đối chiếu):**" + gap + full.translate(symbols)
                page.close()
            except Exception as error:
                text, tables = "", []
                reasons = [f"lỗi khi chuyển đổi: {error}"]
                failed.append(number)
            if reasons:
                need_image[number] = reasons
                chunks.append(f"> **[CẦN ĐỌC ẢNH]** {'; '.join(reasons)}.")
            if tables:
                with_tables.append(number)
            if text:
                chunks.append(text)
            if args.render and (reasons or (args.render_tables and (tables or number in unruled))):
                images.append(render_page(source, index, args.render, args.pdf.stem, args.dpi))

    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text("\n\n".join(chunks) + "\n", encoding="utf-8")

    print(f"Đã ghi: {output}")
    print(f"Số trang đã chuyển: {len(pages)}/{total}")
    if need_image:
        print("Cần đọc ảnh:")
        by_reason = {}
        for number, reasons in need_image.items():
            for reason in reasons:
                by_reason.setdefault(reason, []).append(number)
        for reason, numbers in by_reason.items():
            print(f"  {reason}: trang {ranges(numbers)}")
    else:
        print("Cần đọc ảnh: không phát hiện trang nào")
    if with_tables:
        print(f"Có bảng, phải soát lại: trang {ranges(with_tables)}")
    if unruled:
        print(f"Bố cục nhiều cột không kẻ (công thức hoặc bảng), phải soát: trang {ranges(unruled)}")
    for image in images:
        print(f"Ảnh: {image}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
