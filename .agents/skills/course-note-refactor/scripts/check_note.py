"""Read-only checks for the Markdown conventions used by course-note-refactor."""

import argparse
import re
from collections import Counter
from pathlib import Path


FENCE = re.compile(r"^ {0,3}((?:`{3,}|~{3,}))(.*)$")
QUOTE = re.compile(r"^ {0,3}>[ \t]?")
INLINE_CODE = re.compile(r"(?<!`)(`+)(?!`).*?(?<!`)\1(?!`)")
FOOTNOTE = re.compile(r"(?<!\\)\[\^(\d+)\]")
DEFINITION = re.compile(r"^\[\^(\d+)\]:")
MATH_DOLLAR = re.compile(r"\\.|(?<!\$)\$(?!\$)")
MATH_BRACE = re.compile(r"\\.|[{}]")
TAG = re.compile(r"\\tag\{([^{}]+)\}")
SEPARATOR_CELL = re.compile(r":?-{3,}:?")
BRACKET_SYNTAX = re.compile(
    r"!?\[\[[^\]\n]+\]\]|!?\[[^\]\n]*\]\([^\n)]*\)"
    r"|\[\^[^\]\n]+\]|\[!(?:[\w-]+)\]"
    r"|\[(?:图片[^\]\n]*|(?:图|figure)\s*P?\d[^\]\n]*)\]",
    re.IGNORECASE,
)
TOKEN = re.compile(r"\\.|[|\[]")


def body_lines(source):
    """Yield line number, quote depth, and text outside metadata and code."""
    lines = source.splitlines()
    start = 0
    if lines and lines[0].strip() == "---":
        end = next(
            (index for index, line in enumerate(lines[1:], 1) if line.strip() == "---"),
            None,
        )
        if end is None:
            raise ValueError("Frontmatter 未闭合")
        start = end + 1

    fence = None
    for number, line in enumerate(lines[start:], start + 1):
        depth = 0
        while match := QUOTE.match(line):
            line = line[match.end():]
            depth += 1

        if fence and depth < fence[1]:
            raise ValueError(f"第 {fence[2]} 行的代码围栏未闭合")
        match = FENCE.match(line)
        if fence:
            if match and depth == fence[1] and match[1].startswith(fence[0]) and not match[2].strip():
                fence = None
        elif match:
            fence = (match[1], depth, number)
            yield number, depth, ""
        else:
            yield number, depth, line

    if fence:
        raise ValueError(f"第 {fence[2]} 行的代码围栏未闭合")


def table_cells(line):
    """Split on Markdown table separators, respecting escaped pipes."""
    line = line.strip()
    columns = [match.start() for match in TOKEN.finditer(line) if match[0] == "|"]
    if not columns:
        return []
    boundaries = [-1, *columns, len(line)]
    cells = [line[a + 1:b].strip() for a, b in zip(boundaries, boundaries[1:])]
    return cells[int(columns[0] == 0):len(cells) - int(columns[-1] == len(line) - 1)]


def formula_tags(lines):
    return [tag for _, _, line in lines for tag in TAG.findall(INLINE_CODE.sub("", line))]


def math_braces_balanced(formula):
    balance = 0
    for token in MATH_BRACE.findall(formula):
        if token == "{":
            balance += 1
        elif token == "}":
            balance -= 1
            if balance < 0:
                return False
    return balance == 0


def check(lines):
    refs = {}
    defs = Counter()
    table_width = None
    display_depth = None
    display_start = None
    display_lines = []
    previous_line, previous_depth = "", None
    for number, depth, line in lines:
        prose = INLINE_CODE.sub(" ", line)
        display = prose.strip()
        if display_depth is not None and depth < display_depth:
            yield f"第 {number} 行前的块级公式未闭合"
            display_depth = None
        if display_depth is not None or display.startswith("$$"):
            closing = display.endswith("$$")
            if display_depth is not None:
                display_lines.append(display[:-2] if closing else display)
                if closing:
                    if not math_braces_balanced("\n".join(display_lines)):
                        yield f"第 {display_start} 行的块级公式花括号不配对"
                    display_depth = None
            elif len(display) == 2 or not closing:
                display_depth = depth
                display_start = number
                display_lines = [display[2:]]
            elif not math_braces_balanced(display[2:-2]):
                yield f"第 {number} 行的块级公式花括号不配对"
            table_width = None
            previous_line, previous_depth = "", depth
            continue

        dollars = [token.start() for token in MATH_DOLLAR.finditer(prose) if token[0] == "$"]
        if len(dollars) % 2:
            yield f"第 {number} 行的行内公式未闭合"
        prose_parts = []
        cursor = 0
        for start, end in zip(dollars[::2], dollars[1::2]):
            if not math_braces_balanced(prose[start + 1:end]):
                yield f"第 {number} 行的行内公式花括号不配对"
            prose_parts.append(prose[cursor:start])
            cursor = end + 1
        prose_parts.append(prose[cursor:])
        prose = " ".join(prose_parts)

        cells = table_cells(line)
        if cells and all(SEPARATOR_CELL.fullmatch(cell) for cell in cells) and previous_depth == depth:
            header = table_cells(previous_line)
            if header:
                table_width = len(header)
        is_table_row = table_width is not None and bool(cells) and previous_depth == depth
        if is_table_row:
            if len(cells) != table_width:
                yield f"第 {number} 行表格有 {len(cells)} 列，表头有 {table_width} 列"
        else:
            table_width = None
            text = BRACKET_SYNTAX.sub("", prose)
            if any(token[0] == "[" for token in TOKEN.finditer(text)) and re.search(r"\[.*\]", text):
                yield f"第 {number} 行有字面方括号，请核对转义"
        previous_line, previous_depth = line, depth

        definition = DEFINITION.match(line)
        if definition and depth == 0:
            defs[definition[1]] += 1
            prose = prose[definition.end():]
        for ref in FOOTNOTE.findall(prose):
            refs.setdefault(ref, number)

    if display_depth is not None:
        yield "文件结尾的块级公式未闭合"
    for ref, number in refs.items():
        if not defs[ref]:
            yield f"第 {number} 行脚注 [^{ref}] 缺少定义"
    for ref, count in defs.items():
        if ref not in refs:
            yield f"脚注 [^{ref}] 缺少引用"
        if count > 1:
            yield f"脚注 [^{ref}] 有 {count} 个定义"
    if list(refs) != [str(index) for index in range(1, len(refs) + 1)]:
        yield f"脚注应按首次引用顺序从 1 编号，当前为 {', '.join(refs)}"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("note", type=Path)
    parser.add_argument("--source", type=Path, help="Compare the ordered LaTeX tags with this source Markdown file.")
    args = parser.parse_args()
    try:
        lines = list(body_lines(args.note.read_text(encoding="utf-8-sig")))
        issues = list(check(lines))
        if args.source:
            source_tags = formula_tags(body_lines(args.source.read_text(encoding="utf-8-sig")))
            note_tags = formula_tags(lines)
            if source_tags and source_tags != note_tags:
                issues.append(f"式号序列有差异，原稿 {source_tags}，笔记 {note_tags}")
            elif not source_tags:
                print("原稿没有 LaTeX 式号，请对照原稿中的纸本式号。")
    except (OSError, ValueError) as exc:
        parser.exit(2, f"{exc}\n")

    for issue in issues:
        print(issue)
    if not issues:
        print("脚注、表格、围栏、字面方括号和公式检查通过。")
    return int(bool(issues))


if __name__ == "__main__":
    raise SystemExit(main())
