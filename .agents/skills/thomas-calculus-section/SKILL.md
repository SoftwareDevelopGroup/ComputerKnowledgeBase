---
name: thomas-calculus-section
description: "Transcribe a single section of Thomas' Calculus (15e) into the Obsidian vault's knowledge-note style, working directly from the initial text the user provides (no PDF text extraction). Use when the user asks to 整理 / 转写 / knowledge-base a specific Thomas Calculus section (e.g. '整理 2.1 节', '整理 3.4'). Covers faithful transcription, figure placeholders, the Markdown-table absolute-value pitfall, an in-process formula/language validation step, and a pre-write validation checklist."
agent_created: true
---

# 整理托马斯微积分单节（初始文本 → Obsidian 笔记）

把《Thomas' Calculus, 15th Edition》某一节，从**用户直接给出的初始文本**出发，
**忠实转写**为 Obsidian 知识笔记（不擅自总结/加 mermaid/加易错点 callout）。

> ⚠️ 本技能**不再从源 PDF 提取文字**。源 PDF 仅作为「图号可疑时的可选目视核对」用途（见第 4 步图注），不再是主流程。所有文字内容以用户给出的**初始文本**为准。

## 输入：初始文本（用户给出）

- 用户会在消息里给出本节内容（可能是已 OCR / 转录的英文教材原文 + LaTeX，或介于原文与笔记之间的草稿）。
- **初始文本即唯一文字来源**：小节边界、例题、定理/公式框、Figure 编号、习题，都从初始文本里识别，**不再**去 PDF 逐页 dump。
- 若初始文本本身不完整（明显缺小节/例题/公式被截断），再向用户确认，而不是自行去 PDF 补抽——除非用户明确要求用 PDF 兜底。
- 内容完整性校验（交付前）改为对照「初始文本」：确保初始文本里的原文/例题/习题都无遗漏、无删减地进入笔记。

## 工作流程

### 0. 通读初始文本，定位结构

先整体读一遍初始文本，列出本节骨架：
- 小节（subsection）划分：如 2.1 下的 "Average and Instantaneous Rates of Change"。
- 教材块类型与位置：`DEFINITION` / `DEFINITIONS` / `THEOREM` / `EXAMPLE` / `PROOF` 段首标记、`boxed rule`（带标题的变换公式框）、页边提示框（sidebar）、Figure 图注。
- 例题范围：每道 EXAMPLE 的题目 + 解答（Solution）边界。
- 公式：编号式 (1)(2)…、独立 `$$...$$`、行内 `$...$`、表格内公式。
- 习题：按 vault 习惯**不并入**本节笔记（见第 5 步）。

> 若用户给出的初始文本里已经带中文/已经是半成稿，仍按「忠实转写 + 校验」处理：以初始文本为底稿，翻译未译处、套 callout、加 frontmatter、改分数为 `\frac`，并在整理中对公式与语言做校验。

### 1. 整理中校验：公式与语言（合理 / 正确）【核心步骤】

**在把内容落盘之前，对每个公式与每段译文字做合理性+正确性检查**，不要机械照抄。校验要点：

#### 1.1 公式正确性（代数/逻辑自洽）
- **重算例题结果**：对每道 EXAMPLE，按题目与已给步骤重新代数推导，确认「最终答案 ↔ 中间步骤 ↔ 题目」三者一致；尤其核对系数、符号、变量替换（如 $\theta=2t$、复合函数内外层）、指数/上下标。
- **特殊值 / 边界值 sanity check**：把 $x=0,1$、定义域端点等代入编号公式，看是否退化/等于预期（如极限、导数公式在常识点是否合理）。
- **维度 / 量纲 / 单调性直觉**：公式形式是否与上下文的物理/几何意义吻合（如变化率应带 `Δy/Δx` 形式、面积/体积公式的量级）。
- **编号式自洽**：`\tag{1}`…`\tag{N}` 的推导链是否衔接，后式是否真的用到了前式编号。

#### 1.2 公式合理性（疑似笔误 / 排版错）
- 若发现「文字叙述 ↔ 公式 ↔ 图」三者冲突（如正文写 "substituting −x/2"，但图中标签与代数推导只得到另一结果），**以图与正确代数推导为准**，不要照抄正文笔误（见坑 #5）。
- 凡不合理/疑似笔误处：**先标注并修正**（修正处加一句简短说明，如「教材此处写为 −x/2，按图与推导应为 −2x」），或显式提请用户确认，**绝不默默照抄一个你知道不对的式子**。
- `\frac` 上下结构、`\sin A\theta / \sin B\theta` 这类**分子分母互换型**高危表达，务必确认方向正确，不要被初始文本/转录的错序带偏。

#### 1.3 语言合理性（翻译 / 术语 / 可读性）
- **术语翻译与同库既有笔记一致**（如 average speed → 平均速率、difference quotient → 差商、tangent line → 切线），不造生僻词。
- 直译腔检查：避免「被给出」「我们有那个…」等机翻口吻，按中文数学教材习惯润色，但**不得改变原意、不得删减内容**。
- 公式在上下文里读起来正确：行内 `$...$` 与中文断句自然衔接，不出现「$f(x)$ 的的导数」之类赘余。

#### 1.4 校验方式
- 优先**人工/代数推演**校验（写出推导或代入特例）。
- 复杂数值可用 Python 复算（仅做**只读计算**，不要用脚本写出笔记正文；正文一律用 Write 工具落盘）。
- 校验发现的问题统一汇总到交付说明里，供用户复核。

### 2. 忠实转写（关键：不是激进重构）

遵循 `Templates/知识点笔记模板.md` 与 `数学基础/AGENTS.md`，但采用**忠实转写**模式：
- 顶部：`[!info] 📘 本节引言`（1–2 句说明本节解决什么问题）。
- **不**加顶部 `[[#...]]` 导航目录（TOC）——用户要求笔记不要有目录。
- 教材块的英文标签（`DEFINITION` / `DEFINITIONS` / `THEOREM` / `EXAMPLE` 等）**必须原样写进 callout 标题**，格式参照 `2.6`（先类型、再 `📐`/`✏️`、再标签、再 ` — `、再英文标题、最后中文括号）：
  - `> [!definition] 📐 DEFINITIONS — <英文标题>（<中文标题>）`
  - `> [!definition] 📐 DEFINITION — <英文标题>（<中文标题>）`
  - `> [!theorem] 📐 THEOREM 11 — <英文标题>（<中文标题>）`
  - `> [!example] ✏️ EXAMPLE 1 — <英文标题>（<中文标题>）`
  - 定义/定理类用 `📐`，例题用 `✏️`；`DEFINITIONS`（复数，含多条相关定义）与 `DEFINITION`（单条）要区分清楚，不要把教材的 `DEFINITIONS` 笼统写成中文或漏标。
- **不**另加 mermaid、`[!warning]`、`[!summary]`、"易错点"等个人发挥——只呈现教材内容。
- **正文必须译为中文（与同库 2.x 笔记对齐）**：本库已有的托马斯微积分分节笔记（如 `2.1 Rates of Change and Tangent Lines to Curves.md`）正文均为中文，英文只保留在分节标题、例题标题与术语括号中（如「平均速率（average speed）」、「差商（difference quotient）」）。新整理的分节须把定义、例题、小结等主体**全部译为中文**，不得整段保留英文教材原文；保留的英文仅限于分节/例题标题与术语括号。
- **绝不删减教材内容**：转写与编辑时，不得删除任何教材原文/例题/习题/推导，**除非用户明确指示**。改格式、修公式、挪位置都只能在保留全部内容的前提下进行。脚本批量替换前必须先备份原文并校验边界唯一，避免误删大段内容（曾因边界误匹配误删一节的习题 21–46 与附录）。
- 公式：`$...$` 行内、`$$...$$` 独立；教材编号式 (1)(2) 用 `\tag{1}`。
- **除法用正式分数形式**：转写时**尽量不用 `/` 斜杠表示除法**，一律写成分子在上、分母在下的横线分数（LaTeX 用 `\frac{分子}{分母}`）。例如 `$x^2+1/x-2$` 应写为 `$\frac{x^2+1}{x-2}$`；即使行内短式也优先 `\frac` 而非 `a/b`。教材原本用横线分数的，必须保持横线分数；仅当教材本身以 `÷` 或斜杠排布且改写会扭曲原意时才保留斜杠。
- 紧凑排版：短公式行内化，连续推导并入单个 `$$...$$`（`aligned`/`cases`）。

### 3. Frontmatter（与同库 1.x 笔记同 schema）

```yaml
---
domain: 数学基础
subject: 托马斯微积分
type: knowledge
chapter: Chapter 2 Limits and Continuity
section: 2.1 Rates of Change and Tangent Lines to Curves（变化率与曲线切线）
tags: [微积分, 极限与连续, 变化率, 切线, 割线, 托马斯微积分]
prerequisites:
  - "[[1.1 Functions and Their Graphs]]"
aliases: [变化率与曲线切线, Rates of Change and Tangent Lines to Curves, 2.1 变化率与曲线切线]
---
```

- **标签只写进 frontmatter 的 `tags` 字段，绝不在笔记正文末尾追加 `#标签` 块**（如 `#微积分`、`#定积分` 等行内标签行）。顶部 H1 标题（`# 5.x ...`）是正规标题，不受影响。2026-08-17 因在 5.3 末尾加了 `#微积分 #积分 #定积分 #黎曼和 #中点法则 #可积性` 被用户纠正，写死此规则。

### 4. 图片：留占位（用户自行粘贴）【硬规则，绝不替用户嵌入】

每处 Figure 留一个占位块，用户把教材图粘贴到 Obsidian 后会生成 `![[Pasted image 时间戳.png]]`。

```
> [!abstract] 🖼️ 插图占位 · Figure 2.1
> 教材原图：曲线 y=f(x) 的割线 PQ，斜率即 Δy/Δx（平均变化率）。
> 操作：在 Obsidian 中将教材图粘贴到此处，生成 `![[Pasted image 时间戳.png]]` 后删除本占位块。
```

**重写时原样保留用户已粘贴的插图**：若笔记中已存在用户手动粘贴的 `![[Pasted image <时间戳>.png]]` 嵌入，**必须原样保留每条嵌入及其尺寸参数，不得删除、不得移动**（重写/编辑/改格式/挪位置都必须保留全部已粘贴嵌入）。

**⚠️ 绝不替用户嵌入图片（写死）**：无论 `Attachments/` 里是否已有对应图片（如 `idx*_full.png`、`Figure X.NN.png`、`Pasted image *.png`），整理/重写笔记时**都不得**用 `![[...]]` 把这些图塞进笔记。用户明确说过"图我自己来放，你不要帮我放"。凡遇到 Figure 处，只留上面的占位块；即便知道 Attachments 里哪张图对应哪个 Figure，也**绝不要**替用户嵌进去（2026-08-14 因替用户嵌入 `idx5_full.png` / `Figure 3.4_cand.png` 被用户纠正）。占位块的"教材原图"描述要写清该图内容，方便用户对照粘贴。

- **核对 Figure 编号（从初始文本出发）**：图号以**初始文本里的 `FIGURE X.YY` / Figure 图注**为准，不盲信占位符旧编号。若初始文本的图号前后矛盾或疑似错标（如页边插图 "Picturing the Product Rule" 并非正式 Figure 3.13，真正 3.13 在下一节），按初始文本实际内容修正或改为描述性说明。
- **可选**：若图号高度可疑且用户允许，可临时用多模态 `Read` 渲染源 PDF 相关页目视确认；用完删除临时 PNG。此为可选项，不是主流程。

### 5. 习题不并入本节笔记

按 vault 习惯，Exercises 单独成"习题"笔记（用户后续可能要求整理）。

## Callout 约定（DEFINITION / THEOREM / EXAMPLE / PROOF / SOLUTION）

教材里的"过程性"内容（证明、解法）**必须放进对应的父 callout 内部**，绝不能开成独立的 `[!proof]` / `[!success]` callout 块（2026-08-17 用户明确纠正：单独开 proof/success callout 太难看）。

- **PROOF（证明）**：写在所属 `[!theorem]` callout **内部**，以加粗 `**Proof.**` 作为段首标记（theorem 正文空一行后接 `**Proof.**` + 证明正文）。证明内部的图、公式同属该 theorem callout。**不要**另开 `[!proof]` 独立 callout。
  > 例：
  > ```
  > > [!theorem] 📐 THEOREM 3 — ...
  > > 若 $f$ 在 $[a,b]$ 上连续……
  > >
  > > **Proof.** 若把最大-最小不等式……
  > > ![[Pasted image ...]]   # 证明中的图也在 theorem callout 内
  > ```
- **SOLUTION（解法）**：写在所属 `[!example]` callout **内部**，以加粗 `**Solution.**`（中文笔记可用 `**解答.**`）作为段首标记（题目空一行后接 `**Solution.**` + 解法正文）。**不要**另开 `[!success]` 独立 callout，也不要写成与 example 同级的普通 `>` 引用块（如 `> **Solution** …` 单独成块）。
  > 例：
  > ```
  > > [!example] ✏️ EXAMPLE 1 — ...
  > > 题目……
  > >
  > > **Solution.** 由题意……
  > > ![[Pasted image ...]]   # 解法中的图也在 example callout 内
  > ```
- 历史传记/页边提示等其它块沿用既有 `[!info]`、`[!abstract]`、`[!quote]`、`[!example]`、`[!definition]`、`[!theorem]` 等类型；**不要自创 proof / success callout 类型**。
- 若某定理在源教材中其证明被例题隔开（如先讲定理、再举例、最后才给证明），仍把证明收进该 theorem 的 `[!theorem]` callout：可把证明移到定理陈述之后（例题之前），或保持原文顺序但用 `**Proof.**` 段首标记接在 theorem 结尾——总之证明正文须与定理处于同一个 callout 内。

## ⚠️ 关键坑（已踩过，务必遵守）

1. **Markdown 表格 + 行内公式的坑**：表格单元格 `$...$` 里的绝对值竖线 `|`（如 `$|x|$`）
   会被当成列分隔符，把公式劈成多列、表格错位。绝对值一律写成 `\lvert \rvert`
   （如 `$\lvert x\rvert$`）。**写完务必校验**：每张表的每行 `|` 数量一致，且单元格内 `$...$` 不含字面 `|`。
2. **脚本批量改表的坑**：用 Python 替换表格时，若按"第一个 `| 题号` 表头"定位 `start`，
   可能误匹配到前面另一个同名表头，从而把中间大段内容（多节习题）一并删除。
   定位块边界要唯一（匹配带特定列的**完整表头**，或先 grep 确认只有一个目标），
   写完务必校验总行数与各节是否齐全。
3. **回车符**：Windows 下脚本写文件可能混入 `\r`；统一用 `open(path,"w",encoding="utf-8")`
   写出，写完 `grep`/`count("\r")` 确认 0 个。
4. **公式框 ≠ DEFINITION 块**：源教材里 "Shift Formulas"、"Scaling and Reflecting Formulas" 这类变换规则是**带标题的框（boxed rule）**，源正文**并未标 DEFINITION**。转写时保留 `[!definition]` 即可，但 callout 标题**不要**强加 `DEFINITION —` 前缀，只写英文标题：`> [!definition] 📐 Shift Formulas（平移公式）`。只有源正文确以 `DEFINITION/DEFINITIONS/THEOREM` 开头的块才加对应前缀。
5. **源初始文本可能有笔误，以图/代数结果为准（整理中必查）**：例如 1.2 EXAMPLE 5 正文解题写 "substituting −x/2 for x"，但图 1.35 子图标签 (c)=`16x⁴+32x³+10`、(b)=`−½x⁴+2x³−5`，且代数推导（水平压缩取 `2x`、再关于 y 轴反射取 `−x` → 替换 `−2x`）只得到 `16x⁴+32x³+10`。凡正文与图/代数结果冲突，以图与正确代数推导为准，不要照抄笔误。这是第 1 步「整理中校验」要抓的典型问题。
6. **初始文本里的 `DEFINITION` 块可能藏在散文里，容易被漏标**：有些 `DEFINITION`/`DEFINITIONS` 不是独立成框，而是（a）出现在**一节最开头、节号之前**，或（b）**内嵌在某段散文讨论中**。忠实转写时容易把这类写成普通段落而漏掉 `[!definition]` 包裹。核对清单：写完后**逐节 grep 初始文本的 `^\s*(DEFINITION|DEFINITIONS|THEOREM)` 行**，与笔记里的 `[!definition]`/`[!theorem]` 数量与位置逐一比对；任何初始文本里有、笔记里却是散文的定义，都补成 `📐 DEFINITION — …（…）` callout。
7. **教材侧边栏/辅助框不要漏掉**：像 "Applying the Power Rule"、"Denoting Functions by u and v"、"Picturing the Product Rule"、"How to Read the Symbols for Derivatives" 这类页边提示框虽不是 Figure/例题/定义，但属于教材正文内容，整理时也应保留。通常用 `[!info]` callout 简短呈现（如 `> [!info] 🔢 Applying the Power Rule`），并在页边插图处写清教材原图描述，不替用户嵌入图片。
8. **LaTeX 反斜杠 / `\tag` 编号的坑（曾致 11.6 节公式编号几乎全失）**：用 `re.sub` 去平移/替换含 `$$` 或 `\tag` 的模式，极易把 `$$` 双美元符破坏成单 `$`（整块公式失效），甚至把 `\tag{2}`…`\tag{11}` **静默删除**（最终只留 `\tag{1}`）。教训与正确做法：
   - **改写含大量公式的笔记时，直接整篇用 Write 工具重写**，正文里写**单**反斜杠（如 `\tag{2}`、`\begin{aligned}`），不要用 `re.sub` / `str.replace` 反复打补丁。
   - 写完后用 Python 校验：`re.findall(r"\\tag\{(\d+)\}", text)` 应返回**完整**编号集合（如 `['1'..'11']`）；且每个 `\tag` 前**恰好 1 个反斜杠**——`re.findall(r"\\\\tag\{\d+\}", text)` 必须为空（ nonempty 即有双反斜杠 `\tag` 会被破坏 MathJax）。
   - 同时校验 `text.count("$$") % 2 == 0`、`"\r" not in text`、`\begin{aligned}` 与 `\end{aligned}` 均以单反斜杠存在。
   - 若发现 `$$` 被 `re.sub` 改坏，**最干净的恢复是整篇重写**，而非再跑一次 `re.sub`（会越改越乱）。同样别用 `s.replace("\\\\","\\")` 这类"全局去双反斜杠"操作——它会把 `aligned` 里的行分隔 `\\` 也一并破坏。
   - **Obsidian MathJax 渲染坑（`\tag` 与 `aligned`）**：Obsidian 内置 MathJax **不支持把 `\tag{N}` 放在 `aligned` 环境内部**——整块会渲染失败（显示为原始 LaTeX 或不渲染）。编号公式若需在多行推导末尾打标签，应把 `\tag{N}` 移到 `aligned` 之外的独立 `$$ ... \tag{N} $$` 显示方程中。此外，`aligned` 块**务必写成多行**（每行 `\\` 单独成行），单行 `aligned` 在 Obsidian 中较脆弱；所有独立编号方程 `(1)(2)...` 一律用顶层 `$$ ... \tag{N} $$`，绝不包在 `aligned` 内。
9. **临时辅助文件必须清理（每节交付前删除）**：若整理过程中生成了辅助脚本与渲染图（如可选图号核对时渲染的 `page_*.png`、`verify_*.py` 等），它们**只用于当节临时核对，绝不能留在知识库里**（会污染库、被 git 跟踪、干扰下次整理）。每节交付前用 `rm` 全部删除，并 `ls` 确认无残留。笔记正文用 Write 工具落盘，不要用含 LaTeX 的 Python 脚本 `f.write` 代写（`build_12_2.py` 正是用普通字符串写出含 LaTeX 的内容，导致 `\b` 被 Python 当成退格转义，`begin{aligned}` 全部失效）。Write 工具写出的反斜杠是安全的；若要批量校验，脚本只做**只读检查**，不要让它负责写出笔记正文。

## 交付前校验（必做）

- **内容完整性（对照初始文本）**：初始文本里的教材原文/例题/习题/推导**无遗漏、无删减**地进入笔记（内容完整性优先于格式）。
- **公式校验（第 1 步已做，这里复核）**：例题结果经重算/代数验证一致；编号式 `\tag` 链路自洽；无分子分母互换等方向性错误；疑似笔误已在正文中修正并说明（或已提请用户确认）。
- **语言校验（第 1 步已做，这里复核）**：术语与同库既有笔记一致；无逐字机翻腔；公式在上下文中读起来正确。
- `$$` 数量必须为偶数（每对一开一闭）。
- `\tag{N}` 公式编号：每个 `\tag` 前**恰好 1 个反斜杠**（`re.findall(r"\\\\tag\{\d+\}", text)` 应为空），且编号集合与初始文本一致（如 `1..11`，未编号的推导式不标 `\tag`）。用 Python 校验后，再人工核对正文里"方程 (N)"的引用是否也都对得上。
- 每张 Markdown 表：各行列数一致；单元格内 `$...$` 无字面 `|`。
- **除法均用 `\frac` 横线分数**：通读公式，确认无 `/` 斜杠除法的式子（如 `a/b`、`(x+1)/(x-2)`），改成 `\frac{...}{...}`（例外：指数 $x^{2/3}$、Leibniz 导数记号 $dy/dx$ 等教材本身使用斜杠的标准写法可保留）。
- 全文 0 个 `\r`、0 个残留 LaTeX 专用命令（`\textbf`、`\textcolor`、`\includegraphics`、`\R`、`longtable`、`\titleformat` 等）。
- Figure 占位块的数量、编号**与初始文本中的 `FIGURE X.YY` / 图注一致**；不要硬凑固定数量，每节实际图数不同。
- 笔记**不含**顶部 `[[#...]]` TOC 目录（用户要求不要目录）。
- 笔记**不含**正文末尾的 `#标签` 块（如 `#微积分` 等行内标签行）——标签只写在 frontmatter 的 `tags` 字段；顶部 H1 标题除外。
- **Proof / Solution 均位于父 callout 内部**：**无**独立的 `[!proof]` / `[!success]` callout 块（2026-08-17 用户纠正：单独开 proof/success callout 太难看）。证明以加粗 `**Proof.**` 作为段首标记、写在所属 `[!theorem]` callout 内；解法以加粗 `**Solution.**`（中文笔记可用 `**解答.**`）作为段首标记、写在所属 `[!example]` callout 内。不要写成与 example/theorem 同级的普通 `>` 引用块。
- **清理本节临时文件**：删除 vault 根目录下本节产生的所有临时脚本与渲染图（`page_*.png` / `verify_*.py` / `locate_*.py` / `dump_*.py` / `render_*.py` / `build_*.py` 等），并 `ls` 确认无残留（详见第 9 条）。笔记正文用 Write 工具落盘，不要用生成脚本代写。
