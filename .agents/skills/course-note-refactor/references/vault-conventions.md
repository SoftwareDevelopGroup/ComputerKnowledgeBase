# Vault 约定速查（course-note-refactor 参考）

> 本文件是 `SKILL.md` 的可直接复制模板集。
> **若目标 vault 已有一套自己的约定（同课程既有笔记 / `AGENTS.md` / `Templates/`），一律以目标 vault 为准，本文件仅作为缺省值。**

---

## 1. Frontmatter 模板

```yaml
---
domain: 计算机系统
type: 概念
status: 已完成
course: 微机原理与接口技术B
chapter: "第01章 微型计算机基础"
section: "1.1 从一段程序认识计算机系统"
order: 101
cssclasses:
  - microcomputer-course
prerequisites: []
tags:
  - 微机原理与接口技术
  - 微型计算机基础
  - 计算机系统概论
source: 《微机原理与接口技术》第 1 章 1.1 从一段程序认识计算机系统
created: 2026-08-31
updated: 2026-08-31
---
```

字段说明：

| 字段 | 取值规则 |
| --- | --- |
| `domain` | 一级目录名（如 `计算机系统`、`数学基础`） |
| `type` | `概念` / `方法` / `题目` / `实验` / `总结` |
| `status` | `已完成` / `待补充` / `草稿` |
| `course` | 课程目录名（如 `微机原理与接口技术B`、`操作系统`） |
| `chapter` | **必须带章名**：`"第01章 微型计算机基础"`，**不能只写 `1`** |
| `section` | **必须带节名**：`"1.1 从一段程序认识计算机系统"`，**不能只写 `"1.1"`** |
| `order` | 排序键，`章号 × 100 + 节号`（1.1 → 101，1.6 → 106，2.3 → 203） |
| `cssclasses` | **必须查证，不得自造**；见下方 R10b 对照表。查不到就省略该字段 |
| `prerequisites` | 前置笔记的 `[[双链]]` 列表；无前置写 `[]` |
| `tags` | 3～5 个，**只写在这里，绝不在正文末尾追加 `#标签`** |
| `source` | 教材名 + 章节 |
| `created` / `updated` | `YYYY-MM-DD`；整理当天用同一天 |

> [!warning] chapter / section 必须带名字
> 用户明确要求过：这两个字段**不能只有数字**。章名照抄目录写法，节名照抄节标题。
> 两者都要**加引号**，否则 `1.1` 会被 YAML 解析成数字。

---

## 1.1 cssclasses 对照表（必须查证，不得自造）

`cssclasses` 给笔记根元素挂 CSS 类名，只有命中 `.obsidian/snippets/*.css` 里真实存在的类名才生效。**自造的类名不报错、也不产生任何效果。**

查证三步：

1. 读 `.obsidian/appearance.json` 的 `enabledCssSnippets`，确认**已启用**的片段；
2. 在对应 `.css` 里 grep 根选择器取真实类名。例如
   `.markdown-preview-view.microcomputer-course, .markdown-source-view.microcomputer-course` → 类名 `microcomputer-course`；
3. 优先沿用**同课程既有笔记**里已用的类名。

本 vault 已启用的片段（`D:\Obsidian\ComputerKnowledgeBase\.obsidian\snippets\`）：

| CSS 片段 | 类名 | 适用课程 |
| --- | --- | --- |
| `microcomputer-course.css` | `microcomputer-course` | 微机原理与接口技术B |
| `operating-system-reading.css` | `os-note` | 操作系统 |
| `computer-network-reading.css` | `network-note` | 计算机网络 |
| `data-structure-notes.css` | `data-structure-note` | 数据结构 |
| `thomas-calculus.css` | `thomas-calculus` | 托马斯微积分（数学基础） |
| `global-readable-width.css` | — | 无类名，全库生效 |

> [!danger] 不要想当然
> `cs-note`、`note`、`knowledge-note`、`course-note` 这类"通用"名字**都不存在**（2026-08-31 误用过 `cs-note`，无效）。

---

## 2. 正文骨架模板

```markdown
# 1.1 从一段程序认识计算机系统

<原文的总起段落，照抄，不自撰导语>

## 1.1.1 小节标题

### 1. 原文编号条目

正文……

> [!definition] 术语（English, ABBR）
> <照抄原文的定义句>

| 对比项 A | 对比项 B |
| --- | --- |
| ... | ... |

[图片X-N]
◆图 X-N 标题              ← 插图占位符原样保留，等用户贴图（不转 [!abstract] 块）

## 1.1.2 小节标题

正文……

[^1]: 脚注定义             ← 脚注定义集中在文末，编号按出现顺序
[^2]: 脚注定义
```

**骨架里刻意没有的东西**（都是用户点名不要的）：

- ❌ H1 下面自撰的定位句（"本节聚焦于……"）
- ❌ `> [!info] 本节主线`
- ❌ 任何 ` ```mermaid ` 流程图
- ❌ `## 关键术语速查` 表
- ❌ `> [!info] 章节导航`
- ❌ 文末校勘块（改动清单写在回复里，见 SKILL.md R8）

---

## 3. Callout 词汇表

```markdown
> [!definition] 标题    # 定义、概念
> [!important] 标题     # 原文的核心结论、"需要特别注意"的段落
> [!example] 标题       # 例子、数值例证（例题一律用它）
> [!info] 标题          # "本书将在第 X 章介绍…"这类指引、原书边角信息
> [!note] 标题          # 一般补充说明（不再用于脚注——脚注一律 [^n]，见 §3.3）
> [!summary] 标题       # 原文已有的归纳段、并列项收成的对照表
> [!tip] 标题           # 原文的补充说明
> [!warning] 标题       # 非法指令、使用限制等提醒段
> [!question] 标题      # 原文以设问形式给出的段落
```

要点：

- **标题用原文措辞，保持中性**。不加"**（重点）**""**（本节核心结论）**"，不写"vs""如何""为什么"这类自撰修辞。
- 内容取自原文，不写自己的理解与引申。
- callout 内可嵌列表、表格；**嵌表格时每一行都要以 `>` 开头**。
- 带标题的 callout 在 Obsidian 中可折叠，长内容建议加标题。
- **按语义使用，不凑类型数**：例题多则 callout 自然多，纯叙述小节少也正常（废止"每小节 ≥1、全篇 ≥4 种"旧指标）。

### 3.1 教材例题的写法

```markdown
> [!example] 【例 1-2】 将十六进制数 64.CH 转换为十进制数。
> 题目解析：与例 1-1 相似，可以利用十六进制数的权展开式，将各项求和，就可以得到对应的十进制数。
>
> 解：
> $$64.CH = 6 \times 16^1 + 4 \times 16^0 + 12 \times 16^{-1} = 100.75$$
```

- 标题照抄 `【例 X-N】` 加原题，便于对照原书。
- 例题内含代码块时，代码块每一行也要以 `>` 开头，且与前后正文之间用 `>` 空行隔开。
- **每题数值都要验算**（见 SKILL.md R6b）。提取稿的算例错误很常见。

### 3.2 表格题注

教材的"表 X-N ……"在 Obsidian 里没有原生题注，用加粗行放在表格上方：

```markdown
**表 1-1 3种数制之间的关系**

| 列 1 | 列 2 |
| :--- | :--- |
| ... | ... |
```

校验时逐表比对**数据行数**，确认提取/转换过程中没有丢行。

### 3.3 脚注的写法（一律 [^n]，不用 [!note] 块）

转换前（提取稿常见形态，脚注夹在正文里）：

```markdown
堆栈段是内存中一个特定的区域①，用于存放寄存器或内存中暂时不用又必须保存的
① 这里的堆栈特指 1.1.5 节中提到的栈，是从内存管理的角度……描述的存储区域。
数据。
```

转换后（引用挂回原词、句子接通、定义归文末）：

```markdown
堆栈段是内存中一个特定的区域[^1]，用于存放寄存器或内存中暂时不用又必须保存的数据。

（文末）
[^1]: 这里的堆栈特指 1.1.5 节中提到的栈，是从内存管理的角度……描述的存储区域。
```

规则（详见 SKILL.md R6c）：

- 编号按正文出现顺序从 1 递增；定义集中在文末。
- **引用不能放代码块/反引号内**（不渲染）——移到代码块前的引导句上。
- 转为脚注后删除内容重复的 `> [!note] 注` 块。
- 正文合法的圈码标记（"指令①/②"、列表项 ①②）不是脚注，原样保留。

### 3.4 正文裸露字面方括号的转义

内存记法等字面方括号出现在正文（非代码块、非反引号）时，`[` 前加 `\` 防双链：

```markdown
指令中的操作数是内存操作数，\[ ]内用 16 位常数表示偏移地址。
指令执行后，AL=\[83000H]，AH=\[83001H]。
```

- 代码块/反引号内的方括号一律不动（如 `MOV AX,[3102H]`、asm 块中的 `[BX][SI]`）。
- `[图片X-N]` 占位符、`[^n]` 脚注、`![[...]]` 嵌入不动。

---

## 4. 插图占位：原样保留，绝不代嵌

原文的占位符**原样保留**，等用户自己换成 `![[Pasted image 时间戳.png]]`（2026-11-13 全 vault 统一，**不再转 `[!abstract]` 块**）：

```markdown
[图片3-13]
◆图 3-13 堆栈段
```

- 编号与题注照抄原文（`[图片X-N]`/`◆图 X-N`、`[图 X-N]`、`[FIGURE X.N]` 等各保留原写法）。
- **绝不**主动把 `assets/`、`Attachments/` 里的图片用 `![[...]]` 嵌进来。
- 用户已粘贴的 `![[Pasted image 时间戳.png]]` 必须**原样保留**（含 `|600` 这类尺寸参数、含 callout 内带 `>` 前缀的）。
- 占位符保持在**原文图注文字附近**，不要集中堆到文末；被插进句子中间的，先接通句子再移回其引用处。

---

## 5. Mermaid / 流程图：默认禁用

**默认不画。** 教材里的流程、结构、时序关系由**图占位**承载，图由用户自己放。

只有当用户**明确说**"画个流程图""画个结构图"时才画，此时：

- 全篇 ≤ 2 个，节点数 ≤ 8。
- 节点文字**必须用引号包裹**，含中文和 `<br/>` 时尤其如此，否则 `(`、`-` 会破坏解析。
- 自检放宽为 `t.count("mermaid") <= 2`。

---

## 6. 自检清单（复制后逐条打勾）

结构

- [ ] Frontmatter 字段完整，且与同课程既有笔记一致
- [ ] **`chapter` / `section` 带章节名，且都加了引号**
- [ ] **`cssclasses` 的类名能在 `.obsidian/snippets/*.css` 中 grep 到**（不是自造的）
- [ ] 标题层级连续（`##` → `###` → `####`），无跳级
- [ ] 原文编号文字保留（`### 1. CPU`、`#### （1）预处理`）
- [ ] **标题与正文之间无空行**；同级 `（1）（2）` 条目紧凑连排（标题 → 正文 → 标题 → 正文）
- [ ] H1 之下是原文总起段落，没有自撰导语

忠于原文

- [ ] **无 `mermaid` 代码块**
- [ ] **无"本节主线""速查表"等自撰概述话术**
- [ ] 定义、例题、数值、"详见第 X 章"指引全部保留
- [ ] 关键术语/数值用脚本 `in` 校验通过
- [ ] 被脚注、图注打断的句子已重连

表达

- [ ] callout 按语义使用：例题一律 `[!example]`，提醒段按语义 `warning/important`；不为凑类型数硬包普通叙述
- [ ] callout 标题中性、取自原文措辞，无评价性后缀
- [ ] 并列项 ≥3 个的已收敛成表格
- [ ] 表格与正文不重复啰嗦

图像与公式

- [ ] 图占位符原样保留、编号与原文 `图 X-N` 数量一致（不转 `[!abstract]` 块）
- [ ] **未嵌入任何图片文件**；用户已贴的 `![[...]]` 原样保留
- [ ] LaTeX 原样保留；绝对值用 `\lvert \rvert`；除法用 `\frac{}{}`
- [ ] **行内公式一律 `$...$`**；反斜杠加圆括号的定界符残留为 **0**（Obsidian 会吞掉反斜杠、裸露 LaTeX 源码，见 SKILL.md R6）；逐行 `$` 个数成对
- [ ] **算子符号未混用**：**相关**一律 `\star`（⋆），**卷积**一律 `\circledast`（⊛）；逐处按语义核对过（判据见 SKILL.md R16d）
- [ ] `\tag{}` 式号连续无缺（与本节应有的区间比对）
- [ ] `chapter` / `section` 之外，**图表编号也与原文一致**（`图 X-N`、`表 X-N`）

脚注与方括号

- [ ] 脚注全部为 `[^n]`：引用/定义配对、编号按出现顺序连续
- [ ] 代码块/反引号内无 `[^n]` 引用（不渲染）
- [ ] 无 ①②③ 残留（正文合法标记如"指令①/②"逐处人工确认后放行）
- [ ] 无 `[!note]` 注块残留
- [ ] 正文裸露字面方括号已 `\[` 转义（代码块/反引号内不动）
- [ ] **`**` 跨度全部能闭合**：收尾 `**` 前为标点、后为汉字的写法（`**术语（English）**的`）会闭合失败，`**` 会裸露并把后文整段加粗 → 一律写成 `**术语**（English）的`

收尾

- [ ] **无"关键术语速查"表**
- [ ] **无"章节导航"callout**
- [ ] 文末无 `#标签` 行、无校勘块（只留脚注定义区）
- [ ] 回复中已逐条列出全部改动（数值/代码、图号/编号/错字、结构分类）；存疑措辞单独列出请用户确认
- [ ] 非 git 跟踪文件已先备份，回报中说明备份位置
- [ ] **不调用 `present_files`**（用户 2026-09-15 明确要求），在回复正文里说明成果与改动

---

> [!danger] 表格检测必须先剥掉 callout 的 `> ` 前缀
> 整理后的笔记里**大多数表格都放在 callout 内部**，每行形如 `> | 列 | 列 |`。若脚本只判断 `line.strip().startswith("|")`，这些行因以 `>` 开头会被整表跳过——实测 17 张表只检出 3 张（2026-09-01 整理《计算机信息安全技术》第 1 章时踩到）。
> 正确做法：先 `s = re.sub(r"^>+\s?", "", s)` 再判断。同理，`callout 计数` 的正则要带 `^>` 行首匹配：`re.findall(r"^> \[!(\w+)\]", t, flags=re.M)`。

## 7. 校验脚本模板

用 `Write` 落成临时 `.py` 再运行（**不要用 `python -c`**，Windows/Git Bash 下反斜杠会静默改写搜索词，导致假阴性）：

```python
import re, io
from collections import Counter

p = r"<绝对路径>"
t = io.open(p, encoding="utf-8").read()

print("字符数:", len(t), "| 行数:", t.count("\n") + 1)

print("\n=== 禁用项检查（应全为 0）===")
for bad in ["mermaid", "关键术语速查", "章节导航", "本节主线", "速查表"]:
    print(f"  {bad}: {t.count(bad)}")

print("\n=== Frontmatter ===")
print(t.split("---")[1].strip())

opens = re.findall(r"^> \[!(\w+)\]", t, flags=re.M)
print("\ncallout:", len(opens), dict(Counter(opens)))

figs = re.findall(r"\[图片[^\]]*\]|\[FIGURE[^\]]*\]|\[图 [^\]]*\]", t)
print("\n图占位符（原样保留，数量与原文比对）:", len(figs))

print("围栏成对:", t.count("```") % 2 == 0)

# 脚注：引用/定义配对、编号按出现顺序（见 SKILL.md R6c）
refs = re.findall(r"\[\^(\d+)\](?!:)", t)
defs = re.findall(r"(?m)^\[\^(\d+)\]:", t)
print("\n脚注引用:", refs)
print("脚注定义:", defs)
print("配对:", sorted(refs, key=int) == sorted(defs, key=int),
      "| 引用按出现顺序:", refs == sorted(refs, key=int))

# 代码块内不应有脚注引用（不渲染）；围栏含 callout 内的 "> ```"
in_fence = False
for i, line in enumerate(t.split("\n"), 1):
    if re.match(r"^>?\s*```", line):
        in_fence = not in_fence
        continue
    if in_fence and re.search(r"\[\^\d+\]", line):
        print(f"  !!代码块内脚注 L{i}: {line.strip()[:80]}")

print("\n圈码残留（逐处人工确认是否为正文合法标记，如'指令①/②'）:")
for i, line in enumerate(t.split("\n"), 1):
    if re.search(r"[①-⑳]", line):
        print(f"  [{i}] {line.strip()[:80]}")
print("[!note] 残留:", len(re.findall(r"\[!note\]", t)))

# `**` 跨度闭合检查：收尾 `**` 前为标点、后为汉字 => 闭合失败（见 SKILL.md R6e）
import unicodedata
def _punct(c):
    return bool(c) and (unicodedata.category(c).startswith("P") or c in "*_~")
def _space(c):
    return (not c) or c.isspace()
bad_bold = []
for m in re.finditer(r"\*\*(.+?)\*\*", t, flags=re.S):
    inner = m.group(1)
    prev_c = t[m.start() - 1] if m.start() > 0 else ""
    next_c = t[m.start() + 2]
    cprev = inner[-1] if inner else ""
    cnext = t[m.end()] if m.end() < len(t) else ""
    ok_open = (not _space(next_c)) and ((not _punct(next_c)) or _space(prev_c) or _punct(prev_c))
    ok_close = (not _space(cprev)) and ((not _punct(cprev)) or _space(cnext) or _punct(cnext))
    if not (ok_open and ok_close):
        bad_bold.append((m.start(), m.group(0)[:60]))
print("\n` **` 跨度闭合异常（应为 0，异常时改成 `**中文**（English）`）:", len(bad_bold))
for pos, sp in bad_bold:
    print(f"  !!@{pos}: {sp}")

# 正文裸露方括号：跳过 frontmatter/围栏/表格行，剥掉双链/嵌入与行内代码（见 SKILL.md R6d）
lines = t.split("\n")
fm_end = 0
if lines and lines[0].strip() == "---":
    for j in range(1, len(lines)):
        if lines[j].strip() == "---":
            fm_end = j + 1   # 闭合 --- 的 1-based 行号
            break
in_fence = False
for i, line in enumerate(lines, 1):
    if i <= fm_end:
        continue
    if re.match(r"^>?\s*```", line):
        in_fence = not in_fence
        continue
    if in_fence:
        continue
    s = re.sub(r"^>+\s?", "", line)
    if s.startswith("|"):    # 表格单元格内单个方括号记法无链接风险，不动
        continue
    s = re.sub(r"!?\[\[[^\]]*\]\]", "", s)
    s = re.sub(r"`[^`]*`", "", s)
    if re.search(r"(?<!\\)\[(?!\^|!|图片)", s):
        print(f"  !!未转义方括号 L{i}: {line.strip()[:80]}")

print("\n例题数:", len(re.findall(r"\[!example\]", t)), "（应与原文例题数一致）")

print("\n=== 行内公式定界符 ===")
print("  反斜杠圆括号残留:", t.count(r"\("), t.count(r"\)"), "（应为 0 0）")
print("  顶层公式块 $$ 计数:", t.count("$$"))
odd = [(i, l.strip()[:80]) for i, l in enumerate(t.split("\n"), 1) if l.count("$") % 2]
print("  $ 个数为奇数的行:", odd or "无")

# 算子符号：相关 ⋆ = \star，卷积 ⊛ = \circledast（绝不可互换，见 SKILL.md R16d）
print("\n=== 算子符号（逐行核对语义）===")
star, circ = t.count(r"\star"), t.count(r"\circledast")
print(f"  \\star(相关)={star}  \\circledast(卷积)={circ}")
for i, line in enumerate(t.split("\n"), 1):
    if r"\star" in line or r"\circledast" in line:
        print(f"  [{i}] {line.strip()[:110]}")
# 病征：同一句内符号完全重复，说明提取稿的压平没有被还原
print("  !!同一句内重复病征:", re.findall(r"\\star[^\\]{0,40}\\star[^\\]{0,40}\\star", t) or "无")

# 式号序列：与"本节应有的区间"直接比对，比只统计个数可靠
tags = re.findall(r"\\tag\{([^}]*)\}", t)
print("\n式号:", tags)
print("  连续无缺:", tags == sorted(tags, key=lambda x: [int(n) for n in x.split("-")]))

# 表格：行数 + 每行列数一致性（跨列合并表头改排后尤其要查，见 SKILL.md R4）
tbl, cur = [], []
for line in t.split("\n"):
    s = line.strip()
    s = re.sub(r"^>+\s?", "", s)   # 必须去掉 callout 的 "> " 前缀，否则 callout 内的表格全部漏检
    if s.startswith("|"):
        cur.append(s)
    else:
        if cur:
            tbl.append(cur); cur = []
if cur:
    tbl.append(cur)
print("\n=== 表格 ===")
for i, tb in enumerate(tbl):
    cols = sorted({len(r.split("|")) - 2 for r in tb})
    print("  表%d: 行=%d 列数分布=%s %s" % (i + 1, len(tb), cols, "OK" if len(cols) == 1 else "!!列数不一致"))

# cssclasses 查证：enabledCssSnippets 元素不带 .css 后缀，别用 r'"([^"]+\.css)"'
import os, json
app = json.load(io.open(r"<vault>/.obsidian/appearance.json", encoding="utf-8"))
enabled = app.get("enabledCssSnippets", [])
cls = re.findall(r"cssclasses:\s*\n\s*-\s*(\S+)", t)
print("\n已启用片段:", enabled, "| 使用类名:", cls)
for cl in cls:
    hit = [e for e in enabled
           if os.path.exists(rf"<vault>/.obsidian/snippets/{e}.css")
           and ("." + cl) in io.open(rf"<vault>/.obsidian/snippets/{e}.css", encoding="utf-8").read()]
    print(f"  {cl}: {'命中 ' + str(hit) if hit else '!!未命中，类名无效'}")

print("\n--- 标题 ---")
for line in t.split("\n"):
    if re.match(r"^#{1,6} ", line):
        print(" ", line)

keys = ["<关键术语1>", "<关键术语2>", "<数值3>"]
print("\n缺失:", [k for k in keys if k not in t] or "无")
```

跑完务必删除临时脚本。

---

## 8. 写作 skill 文档本身的坑

**嵌套代码围栏**：若某个代码块里要展示"含内层三反引号的示例"，外层必须用 **4 个反引号** 包裹，否则会提前闭合、渲染错乱（2026-08-31 已踩）。
