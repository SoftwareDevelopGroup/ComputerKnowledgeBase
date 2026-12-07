---
name: course-note-pdf-translate
description: 把教材 PDF 转录并翻译为 Obsidian 课程笔记：逐页提取文字、定位章节/例题/图表与图注、扫描页按用户选择处理，英文教材译为中文，再按 course-note-refactor 的版式写入知识库并校验。用于“把某章 PDF 整理成笔记”“PDF 教材转录/翻译/入库”“扫描版教材转写”等请求。
metadata:
  agent_created: true
---

# 教材 PDF 转录与翻译

## 概览

输入教材 PDF（整本或页码范围），产出符合库内规范的课程笔记。本技能负责 PDF 侧的页级提取、扫描页处理、结构定位与英译中；版式、callout、公式、脚注、Frontmatter 与校验一律沿用 `course-note-refactor`，不在此重复。

命令均在库根目录执行，脚本路径写作 `.agents/skills/course-note-pdf-translate/scripts/extract_pdf.py`。

## 工作流

### 1. 确认输入

- 记录 PDF 绝对路径、页码范围、课程名、目标笔记路径。用户未给出时，按同课程目录、既有笔记命名（如“第06章 虚拟存储器.md”）和 Frontmatter 惯例推断，并在回复中登记假设。
- 目标笔记已存在时以其当前内容为准增量编辑；用户指定新路径则写新路径，不覆盖无关文件。
- 提取与渲染产物放库外临时目录（脚本缺省为系统临时目录下 `course-note-pdf/<PDF 名>/`），库内不留中间稿或备份。

### 2. 探测

```bash
python .agents/skills/course-note-pdf-translate/scripts/extract_pdf.py probe "<pdf>" [--pages 1-20]
```

读取输出的页数、`scanned_pages`、`chars` 分布与图片数。字符数低于脚本阈值（30）的页视为扫描页；同书其余页的字符数可作对照。

### 3. 提取文字

```bash
python .agents/skills/course-note-pdf-translate/scripts/extract_pdf.py extract "<pdf>" [--pages ...] [--out <库外目录>]
```

生成 `raw.txt`，每页以 `=== PAGE n ===` 分隔。长稿按页窗口分批读完本次范围，确认页码连续、交界处无重叠和遗漏。双栏、表格、公式、页眉页脚、行末连字符等异常按 [PDF 提取常见问题](references/pdf-layout-pitfalls.md) 处理。

### 4. 扫描页处理（每次都问用户）

出现扫描页时，用 AskUserQuestion 现场给出以下选项，不得静默跳过或凭猜测补写：

- 渲染成图片、由模型读图转写（推荐）：

  ```bash
  python .agents/skills/course-note-pdf-translate/scripts/extract_pdf.py render "<pdf>" --pages 3,7-9 --dpi 200
  ```

  逐页 Read 生成的 PNG，按页转写，并在回复登记“第 n 页为读图转写”。
- 调用 OCR 工具：先探测本机是否已安装（如 `command -v tesseract`）。已安装则按用户确认的语言参数调用；未安装只说明安装方式、体积与用途，不自行安装。
- 跳过：在对应位置写 `> [!question] 待确认：第 n 页为扫描页，未能提取文字。`，并在回复中列出。

同一 PDF 内同类扫描页可按用户的一次选择批量处理；选项本身每次出现都要问。

### 5. 定位结构

在提取稿上标出：节/小节标题、例题、定义/定理、表格与题注、插图与图题、脚注、交叉引用。图位保留原占位写法（`[图片X-N]`、`◆图 X-N`、`[FIGURE X.N]` 等），**只留占位符与题注，不提取、不嵌入 PDF 内的图片**。题注串入别节时按图号与上下文归位。

### 6. 英译中

- 正文译为中文；关键术语初现写「中文（English）」，机构、厂商、缩写、标准、语言、人名与任务名保留英文。
- H1 用双语节名：`# 3.1 中文节名（English Section Title）`。
- 逐句对照原文，核对数字、年份、人名、图注与交叉引用；读音或字形相近的术语按上下文确认。词句残缺但句意明确时按完整句意翻译并登记；互相矛盾的数值保留原文并就近标 `待确认`。
- 细则见 `course-note-refactor/references/advanced-rules.md` 的「英文教材的中译规则」。中文教材只转录，不翻译。

### 7. 交棒 course-note-refactor

先读 `.agents/skills/course-note-refactor/SKILL.md` 与 `references/vault-conventions.md`，再按其规则完成 Frontmatter、标题层级、callout、表格、LaTeX、脚注与插图占位。本技能只补充 PDF 特有的页码映射与扫描页标注，不另立版式。

### 8. 校验与交付

```bash
python .agents/skills/course-note-refactor/scripts/check_note.py "<笔记>" [--source "<原稿>"]
```

长稿写后回读分段交界与结尾。回复中按位置列出：页→节映射、扫描页处理方式、翻译中保留或存疑的术语与数值、Frontmatter 假设、图占位清单。

## 页码与交叉引用

- `=== PAGE n ===` 是 PDF 物理页。原书交叉引用按印刷编号；换算偏移在回复中说明，不擅改原书编号。
- 页眉页脚、水印、印刷页码不写入笔记，只用于建立页映射。

## 脚本与依赖

- `scripts/extract_pdf.py`：`probe` / `extract` / `render` 三个子命令；输出面向代理的键值文本，异常只打印一行 `error:`。
- 依赖 Python 3 + PyMuPDF（本机已装 2.1）；渲染由 PyMuPDF 完成，不需要 pdftoppm。
- 需要新装系统工具或较大的依赖时，先说明用途、体积与安装位置并等待确认，不代装。

## 资源

- [PDF 提取脚本](scripts/extract_pdf.py)
- [PDF 提取常见问题](references/pdf-layout-pitfalls.md)
- 版式与校验规则：同级目录 `course-note-refactor`
