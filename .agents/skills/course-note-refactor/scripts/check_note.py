#!/usr/bin/env python3
"""课程笔记 Markdown 约定的机械校验（只读，不改文件）。

用法：
    python check_note.py 笔记.md
    python check_note.py 笔记.md --source 原稿.md
    python check_note.py 笔记.md --vault 库根目录

检查项与 SKILL.md 的「校验和交付」一节一致。退出码：0 通过，1 发现问题，2 参数或文件错误。
"""

import argparse
import re
from collections import Counter
from pathlib import Path

# ---- 基础正则 ----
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
DEEP_HEADING = re.compile(r"^(#{4,6})\s+\S")
NUMBERED = re.compile(r"^（([0-9一二三四五六七八九十]+)）")
NUMBER_MAP = {char: index + 1 for index, char in enumerate("一二三四五六七八九十")}
WIKILINK = re.compile(r"(!?)\[\[([^\]\n]+)\]\]")
ASSET_EXT = re.compile(r"\.(png|jpe?g|gif|svg|webp|bmp|tiff?|pdf|mp4|webm|ogg|mp3|wav|m4a|zip)$", re.IGNORECASE)
DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
CHAPTER = re.compile(r"^(第\s*\d+\s*章|附录\s*[A-Za-z]?)\s*\S")


def frontmatter_bounds(lines):
    """返回 (frontmatter 起止行号列表, 正文起始行号)；没有 frontmatter 时返回 (None, 0)。"""
    if not lines or lines[0].strip() != "---":
        return None, 0
    end = next(
        (index for index, line in enumerate(lines[1:], 1) if line.strip() == "---"),
        None,
    )
    if end is None:
        raise ValueError("Frontmatter 未闭合")
    return (1, end), end + 1


def body_lines(source):
    """逐行产出 (行号, 引用深度, 去引用后的文本)，并剔除代码块内容。

    代码围栏的起始行产出空文本，代码内容不产出；围栏未闭合时抛错。
    """
    lines = source.splitlines()
    _, start = frontmatter_bounds(lines)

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


def spacing_rows(source):
    """逐行产出 (行号, 引用深度, 类别, 文本, 围栏信息)。

    类别：text（正文）、blank（空行）、code（代码内容）、fence_open/fence_close。
    """
    lines = source.splitlines()
    _, start = frontmatter_bounds(lines)

    fence = None
    for number, line in enumerate(lines[start:], start + 1):
        depth = 0
        while match := QUOTE.match(line):
            line = line[match.end():]
            depth += 1

        match = FENCE.match(line)
        if fence:
            if match and depth == fence[1] and match[1].startswith(fence[0]) and not match[2].strip():
                fence = None
                yield number, depth, "fence_close", "", ""
            else:
                yield number, depth, "code", "", ""
        elif match:
            fence = (match[1], depth, number)
            yield number, depth, "fence_open", "", match[2].strip()
        else:
            kind = "blank" if not line.strip() else "text"
            yield number, depth, kind, line, ""
    if fence:
        raise ValueError(f"第 {fence[2]} 行的代码围栏未闭合")


def table_cells(line):
    """按 Markdown 表格分隔符拆分单元格，转义的竖线不拆分。"""
    line = line.strip()
    columns = [match.start() for match in TOKEN.finditer(line) if match[0] == "|"]
    if not columns:
        return []
    boundaries = [-1, *columns, len(line)]
    cells = [line[a + 1:b].strip() for a, b in zip(boundaries, boundaries[1:])]
    return cells[int(columns[0] == 0):len(cells) - int(columns[-1] == len(line) - 1)]


def formula_tags(lines):
    """取出所有 LaTeX 式号 \\tag{...}，用于 --source 比对。"""
    return [tag for _, _, line in lines for tag in TAG.findall(INLINE_CODE.sub("", line))]


def math_braces_balanced(formula):
    """检查一段 LaTeX 的花括号是否配对。"""
    balance = 0
    for token in MATH_BRACE.findall(formula):
        if token == "{":
            balance += 1
        elif token == "}":
            balance -= 1
            if balance < 0:
                return False
    return balance == 0


def check_frontmatter(source):
    """检查 Frontmatter 的字段约定（缺省字段不检查）。"""
    lines = source.splitlines()
    bounds, _ = frontmatter_bounds(lines)
    if bounds is None:
        yield "缺少 Frontmatter"
        return
    start, end = bounds
    header = lines[start:end]

    fields = {}
    current = None
    for raw in header:
        match = re.match(r"^([A-Za-z_][\w-]*):\s*(.*)$", raw)
        if match:
            current = match.group(1)
            fields[current] = {"line": header.index(raw) + start + 1, "value": match.group(2).strip(), "items": []}
        elif current and re.match(r"^\s+-\s*", raw):
            fields[current]["items"].append(re.sub(r"^\s+-\s*", "", raw).strip())

    for key in ("chapter", "section"):
        field = fields.get(key)
        if not field:
            continue
        value = field["value"]
        if not (value.startswith('"') and value.endswith('"')) or len(value) < 2:
            yield f"第 {field['line']} 行 {key} 应使用带引号的字符串"
            continue
        inner = value[1:-1].strip()
        if not inner:
            yield f"第 {field['line']} 行 {key} 不能为空"
        elif key == "chapter" and not CHAPTER.match(inner):
            yield f"第 {field['line']} 行 chapter 应带章号或附录号及名称，如 \"第01章 章名\"、\"附录A 实验\""

    for key in ("created", "updated"):
        field = fields.get(key)
        if field and not DATE.match(field["value"]):
            yield f"第 {field['line']} 行 {key} 应使用 YYYY-MM-DD 格式"
    created = fields.get("created")
    updated = fields.get("updated")
    if created and updated and DATE.match(created["value"]) and DATE.match(updated["value"]):
        if updated["value"] < created["value"]:
            yield f"第 {updated['line']} 行 updated 早于 created"

    order = fields.get("order")
    if order and not re.fullmatch(r"-?\d+", order["value"]):
        yield f"第 {order['line']} 行 order 应为整数"

    prereq = fields.get("prerequisites")
    if prereq:
        if prereq["value"] not in ("", "[]"):
            yield f"第 {prereq['line']} 行 prerequisites 应写成 [] 或引号包裹的双链列表"
        for item in prereq["items"]:
            if not re.fullmatch(r'"\[\[[^\]\n]+\]\]"', item):
                yield f"第 {prereq['line']} 行 prerequisites 的前置双链应加引号，如 - \"[[笔记]]\""


def check_headings(rows):
    """检查标题层级与紧凑排版。"""
    h1 = []
    h2 = []
    for number, depth, kind, text, _ in rows:
        if kind != "text" or depth != 0:
            continue
        stripped = text.strip()
        if re.match(r"^#\s", stripped):
            h1.append(number)
        elif re.match(r"^##\s", stripped):
            h2.append(number)

    if len(h1) > 1:
        yield f"第 {h1[1]} 行出现多个一级标题"
    if h1 and h2 and h2[0] < h1[0]:
        yield f"第 {h1[0]} 行一级标题应位于二级标题之前"


def item_number(text):
    """返回行首 （n） 标记的数值（支持中文数字），没有标记时返回 None。"""
    text = re.sub(r"^#{1,6}\s+", "", text.strip())
    match = NUMBERED.match(text)
    if not match:
        return None
    token = match.group(1)
    return int(token) if token.isdigit() else NUMBER_MAP.get(token)


def check_spacing(rows):
    """检查标题后空行、同级编号项间距、五级编号标题块间距。"""
    last_numbered_heading = {}

    for index, (number, depth, kind, text, _) in enumerate(rows):
        if kind != "text":
            continue
        stripped = text.strip()

        heading = DEEP_HEADING.match(stripped)
        if heading and depth == 0:
            next_kind = rows[index + 1][2] if index + 1 < len(rows) else None
            if next_kind == "blank":
                yield f"第 {number} 行标题后有空行，标题应紧接正文"

        value = item_number(stripped)
        if value is not None:
            previous = index - 1
            while previous >= 0 and rows[previous][2] == "blank":
                previous -= 1
            if previous < index - 1 and rows[previous][2] == "text":
                previous_number = item_number(rows[previous][3])
                if previous_number == value - 1 and rows[previous][1] == depth:
                    yield f"第 {number} 行与前一级编号项之间有空行，同级编号项应紧凑"

        if heading:
            level = len(heading.group(1))
            for deeper in range(level + 1, 7):
                last_numbered_heading.pop(deeper, None)
            if level >= 5 and value is not None:
                previous = last_numbered_heading.get(level)
                if previous == value - 1 and index > 0 and rows[index - 1][2] == "blank":
                    yield f"第 {number} 行的同级编号标题块之间有空行"
                last_numbered_heading[level] = value


def check_fences(rows):
    """检查代码围栏是否带语言标记。"""
    for number, _, kind, _, info in rows:
        if kind == "fence_open" and not info:
            yield f"第 {number} 行代码围栏缺少语言标记，如 ```text"


def check_formula_spacing(rows):
    """检查块级公式前后是否有空行（技能要求独立公式块前后留空行）。"""
    total = len(rows)
    index = 0
    while index < total:
        number, _, kind, text, _ = rows[index]
        stripped = text.strip()
        if kind == "text" and stripped.startswith("$$"):
            single = stripped.endswith("$$") and len(stripped) > 4
            if index > 0 and rows[index - 1][2] != "blank":
                yield f"第 {number} 行块级公式前缺少空行"
            if single:
                if index + 1 < total and rows[index + 1][2] != "blank":
                    yield f"第 {number} 行块级公式后缺少空行"
                index += 1
                continue
            # 多行公式：找到结束的 $$ 行
            close = index + 1
            while close < total:
                _, _, close_kind, close_text, _ = rows[close]
                if close_kind == "text" and close_text.strip().endswith("$$"):
                    break
                close += 1
            if close + 1 < total and rows[close + 1][2] != "blank":
                yield f"第 {rows[close][0]} 行块级公式后缺少空行"
            index = close + 1
            continue
        index += 1


def check_footnote_end(rows):
    """检查脚注定义是否集中在文末。"""
    definitions = []
    last_content = None
    for number, depth, kind, text, _ in rows:
        if kind != "text":
            continue
        stripped = text.strip()
        if depth == 0 and DEFINITION.match(stripped):
            definitions.append(number)
            continue
        last_content = number
    if definitions and last_content and definitions[0] < last_content:
        yield f"脚注定义应集中在文末，第 {definitions[0]} 行的定义之后仍有正文"


def check_links(rows, vault, source):
    """检查双链与嵌入文件是否存在于库中（需 --vault 提供库根目录）。"""
    notes = {path.stem for path in vault.rglob("*.md")}
    files = {path.name for path in vault.rglob("*") if path.is_file()}

    def missing(image, target):
        # 笔记名可能带点号（如 3.2 进程调度），只有资源扩展名才按文件校验
        if ASSET_EXT.search(target):
            return Path(target).name not in files
        if target in notes:
            return False
        if image:
            return Path(target).name not in files
        return not (vault / f"{target}.md").exists()

    # Frontmatter 里的前置双链
    lines = source.splitlines()
    bounds, _ = frontmatter_bounds(lines)
    if bounds:
        start, end = bounds
        for offset, raw in enumerate(lines[start:end], start + 1):
            for item in WIKILINK.finditer(raw):
                image, target = item.group(1) == "!", item.group(2).split("|")[0].split("#")[0].strip()
                if target and not target.startswith(("http://", "https://")) and missing(image, target):
                    yield f"第 {offset} 行双链目标不存在：{target}"

    # 正文里的双链与嵌入
    for number, _, kind, text, _ in rows:
        if kind != "text":
            continue
        for item in WIKILINK.finditer(text):
            image, target = item.group(1) == "!", item.group(2).split("|")[0].split("#")[0].strip()
            if not target or target.startswith(("http://", "https://")):
                continue
            if missing(image, target):
                yield f"第 {number} 行{'嵌入文件' if image else '双链目标'}不存在：{target}"


def check_content(lines):
    """检查公式、表格、方括号与脚注配对（沿用正文行流，已剔除代码内容）。"""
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


def issue_line(message):
    """取问题描述中的行号，用于按位置排序输出。"""
    match = re.search(r"第 (\d+) 行", message)
    return int(match.group(1)) if match else 10 ** 9


def main():
    parser = argparse.ArgumentParser(description="课程笔记 Markdown 约定的机械校验（只读）")
    parser.add_argument("note", type=Path, help="待检查的笔记")
    parser.add_argument("--source", type=Path, help="原稿 Markdown，用于比对 LaTeX 式号顺序")
    parser.add_argument("--vault", type=Path, help="库根目录，用于检查双链和嵌入文件是否存在")
    args = parser.parse_args()

    try:
        source = args.note.read_text(encoding="utf-8-sig")
        rows = list(spacing_rows(source))
        issues = (
            list(check_frontmatter(source))
            + list(check_headings(rows))
            + list(check_spacing(rows))
            + list(check_fences(rows))
            + list(check_formula_spacing(rows))
            + list(check_footnote_end(rows))
            + list(check_content(body_lines(source)))
        )
        if args.vault:
            if not args.vault.is_dir():
                parser.exit(2, f"库目录不存在：{args.vault}\n")
            issues += list(check_links(rows, args.vault, source))
        if args.source:
            source_tags = formula_tags(body_lines(args.source.read_text(encoding="utf-8-sig")))
            note_tags = formula_tags(body_lines(source))
            if source_tags and source_tags != note_tags:
                issues.append(f"式号序列有差异，原稿 {source_tags}，笔记 {note_tags}")
            elif not source_tags:
                print("原稿没有 LaTeX 式号，请对照原稿中的纸本式号。")
    except (OSError, ValueError) as exc:
        parser.exit(2, f"{exc}\n")

    issues.sort(key=issue_line)
    for issue in issues:
        print(issue)
    if not issues:
        heading = "Frontmatter、标题、间距、代码围栏、公式、脚注、表格和方括号检查通过"
        if args.vault:
            heading += "，双链和嵌入文件均存在"
        print(heading + "。")
    return int(bool(issues))


if __name__ == "__main__":
    raise SystemExit(main())
