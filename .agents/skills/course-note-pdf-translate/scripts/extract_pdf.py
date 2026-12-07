#!/usr/bin/env python3
"""教材 PDF 的探测、逐页文字提取与扫描页渲染。

子命令：
  probe   报告页数、每页字符数、疑似扫描页、图片数与元数据
  extract 逐页提取文字到库外临时目录 raw.txt（=== PAGE n === 分隔）
  render  把指定页渲染为 PNG，供模型读图转写扫描页

只依赖 PyMuPDF。输出为面向代理的单行键值文本，异常只打印一行错误。
"""

import argparse
import re
import sys
import tempfile
from pathlib import Path

SCAN_CHARS = 30
DEFAULT_DPI = 200


def _setup_stdout() -> None:
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass


def _load_pymupdf():
    try:
        import pymupdf  # type: ignore

        return pymupdf
    except ImportError:
        try:
            import fitz as pymupdf  # type: ignore

            return pymupdf
        except ImportError:
            return None


def fail(message: str, code: int = 1) -> None:
    print(f"error: {message}", file=sys.stderr)
    sys.exit(code)


def safe_stem(path: Path) -> str:
    stem = re.sub(r'[<>:"/\\|?*]', "_", path.stem).strip() or "pdf"
    return stem[:80]


def workdir(pdf: Path, out: str | None) -> Path:
    if out:
        target = Path(out).expanduser().resolve()
    else:
        target = Path(tempfile.gettempdir()) / "course-note-pdf" / safe_stem(pdf)
    target.mkdir(parents=True, exist_ok=True)
    return target


def open_pdf(raw_path: str):
    pymupdf = _load_pymupdf()
    if pymupdf is None:
        fail("缺少 PyMuPDF，请先安装：python -m pip install pymupdf", 2)
    path = Path(raw_path).expanduser()
    if not path.is_file():
        fail(f"文件不存在：{path}")
    try:
        doc = pymupdf.open(path)
    except Exception as exc:  # noqa: BLE001 - 统一转成单行错误
        fail(f"无法打开 PDF：{exc}")
    if doc.needs_pass:
        fail("PDF 已加密，需先去密码后重试")
    return doc, path.resolve()


def parse_pages(spec: str | None, total: int) -> list[int]:
    """解析 1,3-5 形式的页码，返回 0 基索引。"""
    if not spec:
        return list(range(total))
    pages: set[int] = set()
    for part in spec.split(","):
        part = part.strip()
        if not part:
            continue
        try:
            if "-" in part:
                first, last = (int(x) for x in part.split("-", 1))
            else:
                first = last = int(part)
        except ValueError:
            fail(f"页码格式无效：{part}，示例：1,3-5")
        if first < 1 or last > total or first > last:
            fail(f"页码越界：{part}（共 {total} 页）")
        pages.update(range(first - 1, last))
    return sorted(pages)


def page_chars(page) -> int:
    return len(page.get_text("text").strip())


def to_ranges(numbers: list[int]) -> str:
    """[1,2,3,7,9] -> '1-3, 7, 9'（输入为 1 基页码）。"""
    if not numbers:
        return "none"
    groups: list[tuple[int, int]] = []
    start = prev = numbers[0]
    for n in numbers[1:]:
        if n == prev + 1:
            prev = n
            continue
        groups.append((start, prev))
        start = prev = n
    groups.append((start, prev))
    return ", ".join(f"{a}" if a == b else f"{a}-{b}" for a, b in groups)


def cmd_probe(args) -> None:
    doc, pdf = open_pdf(args.pdf)
    pages = parse_pages(args.pages, doc.page_count)
    meta = doc.metadata or {}
    rect = doc[0].rect

    chars = []
    images = 0
    for index in pages:
        page = doc[index]
        chars.append((index + 1, page_chars(page)))
        images += len(page.get_images(full=True))

    counts = sorted(c for _, c in chars)
    median = counts[len(counts) // 2] if counts else 0
    scanned = [n for n, c in chars if c < SCAN_CHARS]
    text_pages = len(chars) - len(scanned)
    samples = " ".join(f"{n}={c}" for n, c in chars[:10])
    if len(chars) > 10:
        samples += " ..."

    print(f"pdf: {pdf}")
    print(f"title: {meta.get('title') or '(none)'}")
    print(f"author: {meta.get('author') or '(none)'}")
    print(f"pages: {doc.page_count}")
    print(f"first_page_size: {rect.width:.1f} x {rect.height:.1f} pt")
    print(f"text_pages: {text_pages}/{len(chars)}")
    print(f"scanned_pages: {to_ranges(scanned)}")
    print(f"chars: min={counts[0] if counts else 0} median={median} max={counts[-1] if counts else 0}")
    print(f"sample_page_chars: {samples or '(none)'}")
    print(f"images_total: {images}")


def cmd_extract(args) -> None:
    doc, pdf = open_pdf(args.pdf)
    pages = parse_pages(args.pages, doc.page_count)
    target = workdir(pdf, args.out) / "raw.txt"

    out_lines: list[str] = []
    empty: list[int] = []
    total_chars = 0
    for index in pages:
        text = doc[index].get_text("text", sort=True).rstrip()
        if not text.strip():
            empty.append(index + 1)
        total_chars += len(text)
        out_lines.append(f"=== PAGE {index + 1} ===")
        out_lines.append(text)
        out_lines.append("")

    try:
        target.write_text("\n".join(out_lines), encoding="utf-8", newline="\n")
    except OSError as exc:
        fail(f"无法写入 {target}：{exc}")

    print(f"wrote: {target}")
    print(f"pages: {to_ranges([i + 1 for i in pages])} ({len(pages)})")
    print(f"chars: {total_chars}")
    print(f"empty_pages: {to_ranges(empty)}")


def cmd_render(args) -> None:
    doc, pdf = open_pdf(args.pdf)
    pages = parse_pages(args.pages, doc.page_count)
    if not args.pages:
        fail("render 需要 --pages，例如 --pages 3,7-9", 2)
    dpi = max(72, min(600, args.dpi))
    target = workdir(pdf, args.out) / "render"
    target.mkdir(parents=True, exist_ok=True)

    for index in pages:
        page = doc[index]
        pix = page.get_pixmap(dpi=dpi)
        image = target / f"page-{index + 1:04d}.png"
        try:
            pix.save(image)
        except OSError as exc:
            fail(f"无法写入 {image}：{exc}")
        print(f"{image} ({pix.width}x{pix.height})")
    print(f"pages: {to_ranges([i + 1 for i in pages])} dpi={dpi}")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="教材 PDF 探测、逐页提取与扫描页渲染",
        epilog="示例：extract_pdf.py probe book.pdf --pages 1-20",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    probe = sub.add_parser("probe", help="报告页数、每页字符数与扫描页")
    probe.add_argument("pdf")
    probe.add_argument("--pages", help="页码范围，如 1,3-5；缺省整本")
    probe.set_defaults(func=cmd_probe)

    extract = sub.add_parser("extract", help="逐页提取文字到 raw.txt")
    extract.add_argument("pdf")
    extract.add_argument("--pages", help="页码范围，如 1,3-5；缺省整本")
    extract.add_argument("--out", help="输出目录，缺省为系统临时目录下的 course-note-pdf/<文件名>/")
    extract.set_defaults(func=cmd_extract)

    render = sub.add_parser("render", help="把指定页渲染为 PNG")
    render.add_argument("pdf")
    render.add_argument("--pages", required=True, help="页码范围，如 3,7-9")
    render.add_argument("--dpi", type=int, default=DEFAULT_DPI, help=f"渲染分辨率，缺省 {DEFAULT_DPI}")
    render.add_argument("--out", help="输出目录，缺省为系统临时目录下的 course-note-pdf/<文件名>/")
    render.set_defaults(func=cmd_render)
    return parser


def main() -> None:
    _setup_stdout()
    args = build_parser().parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
