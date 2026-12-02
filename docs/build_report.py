"""按电子科技大学标准实验报告模板生成读书笔记系统实验报告。"""
import os

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK, WD_LINE_SPACING
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt

BASE = os.path.dirname(os.path.abspath(__file__))
TEMPLATE = os.path.join(BASE, "template.docx")
OUTPUT = os.path.join(BASE, "..", "读书笔记系统实验报告.docx")
PREVIEW = os.path.join(BASE, "preview.png")

STUDENT = "任皇健"
STUDENT_ID = "2025080903013"
COURSE = "C++语言程序设计"
PROJECT = "AI 编程：快速打造专属读书笔记系统"


def set_cn_font(run, name="宋体", size=12, bold=None):
    run.font.name = name
    run.font.size = Pt(size)
    if bold is not None:
        run.font.bold = bold
    rpr = run._element.get_or_add_rPr()
    rfonts = rpr.get_or_add_rFonts()
    rfonts.set(qn("w:eastAsia"), name)
    rfonts.set(qn("w:ascii"), name)
    rfonts.set(qn("w:hAnsi"), name)


def disable_grid_snap(p):
    ppr = p._p.get_or_add_pPr()
    snap = OxmlElement("w:snapToGrid")
    snap.set(qn("w:val"), "0")
    spacing = ppr.find(qn("w:spacing"))
    if spacing is not None:
        spacing.addprevious(snap)
    else:
        ppr.append(snap)


def add_body(cell, text, indent=True):
    p = cell.add_paragraph()
    pf = p.paragraph_format
    pf.line_spacing = Pt(18.5)
    pf.line_spacing_rule = WD_LINE_SPACING.EXACTLY
    pf.space_before = Pt(0)
    pf.space_after = Pt(0)
    if indent:
        pf.first_line_indent = Pt(24)
    run = p.add_run(text)
    set_cn_font(run, "宋体", 12)
    disable_grid_snap(p)
    return p


def add_code(cell, text):
    p = cell.add_paragraph()
    pf = p.paragraph_format
    pf.line_spacing = Pt(13)
    pf.line_spacing_rule = WD_LINE_SPACING.EXACTLY
    pf.space_before = Pt(2)
    pf.space_after = Pt(2)
    pf.left_indent = Cm(0.9)
    disable_grid_snap(p)
    run = p.add_run(text)
    run.font.name = "Consolas"
    run.font.size = Pt(9.5)
    rpr = run._element.get_or_add_rPr()
    rfonts = rpr.get_or_add_rFonts()
    rfonts.set(qn("w:eastAsia"), "宋体")
    rfonts.set(qn("w:ascii"), "Consolas")
    rfonts.set(qn("w:hAnsi"), "Consolas")
    return p


def clear_extra_paragraphs(cell):
    for p in cell.paragraphs[1:]:
        p._element.getparent().remove(p._element)


def fill_section(cell, blocks):
    clear_extra_paragraphs(cell)
    for block in blocks:
        if isinstance(block, tuple) and block[0] == "code":
            add_code(cell, block[1])
        elif isinstance(block, tuple) and block[0] == "image":
            p = cell.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_before = Pt(6)
            p.paragraph_format.space_after = Pt(2)
            p.add_run().add_picture(block[1], width=Cm(14))
            cap = cell.add_paragraph()
            cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
            cap.paragraph_format.space_after = Pt(6)
            r = cap.add_run(block[2])
            set_cn_font(r, "宋体", 10.5)
        else:
            add_body(cell, block)


def style_heading(row, page_break=False):
    p = row.cells[0].paragraphs[0]
    p.paragraph_format.keep_with_next = True
    if page_break:
        p.paragraph_format.page_break_before = True


doc = Document(TEMPLATE)

# ---------- 封面：课程名称 ----------
cover = doc.paragraphs[9]
cover.runs[1].text = "  " + COURSE + "  "
cover.runs[1].font.underline = True
for r in cover.runs[2:]:
    r.text = ""
    r.font.underline = True

# ---------- 表头：姓名 / 学号 ----------
table = doc.tables[0]

# 八、九 两节从新页开始（在标题段落开头插入分页符）
for idx in (7, 8):
    p = table.rows[idx].cells[0].paragraphs[0]
    br = p.add_run()
    br.add_break(WD_BREAK.PAGE)
    p._p.remove(br._element)
    p._p.insert(1, br._element)

name_cell = table.rows[0].cells[0]
name_cell.paragraphs[0].runs[1].text = STUDENT
set_cn_font(name_cell.paragraphs[0].runs[1], "宋体", 14, True)

id_cell = table.rows[0].cells[1]
run = id_cell.paragraphs[0].add_run(STUDENT_ID)
set_cn_font(run, "宋体", 14, True)

# ---------- 二、项目名称 ----------
project_cell = table.rows[2].cells[0]
run = project_cell.paragraphs[0].add_run(PROJECT)
set_cn_font(run, "宋体", 14, True)

# ---------- 三、实验目的 ----------
purpose = [
    "（1）熟悉 AI 辅助编程的完整流程：用自然语言描述需求，由 AI 生成代码，再人工审阅、运行、验收并迭代修改。",
    "（2）掌握 HTML、CSS、JavaScript 的分工与配合，独立完成结构清晰、样式统一的静态页面。",
    "（3）理解浏览器 localStorage 的读写机制，实现刷新、关闭后重新打开数据仍在的持久化效果。",
    "（4）练习 Git 基本操作与 GitHub 远程仓库协作，将实验成果以可访问的仓库形式交付。",
]
fill_section(table.rows[3].cells[0], purpose)

# ---------- 四、实验内容 ----------
content = [
    "本实验以阿里云云工开物「AI 编程：快速打造专属读书笔记系统」为任务，在 VS Code 中完成一个可用的读书笔记网页。系统由 index.html、style.css、script.js 三个文件组成，不依赖任何框架与构建工具。",
    "（1）需求分析：新建笔记时标题、创建人、内容三项必填；列表展示笔记 ID、标题、内容、创建人、创建时间、修改时间与操作；支持按全部字段、标题、内容、创建人筛选；支持行内编辑与删除二次确认；数据写入 localStorage，刷新后默认展示。",
    "（2）数据模型：每条笔记为 {id, title, content, author, createdAt, updatedAt}，全部笔记以 JSON 数组存入 localStorage 的 reading-notes-v1 键。",
    "（3）功能实现：页面加载时读取数据并渲染；保存时校验必填项、生成自增 ID 与时间戳；编辑时用 editingId 标记当前行；删除前弹出确认框；筛选在内存中完成，不重新读写存储。",
    "（4）验收与交付：使用 Chrome 无头浏览器编写 16 项断言，覆盖增删改查、筛选与持久化；代码通过 Git 提交并推送到 GitHub 公开仓库。",
]
fill_section(table.rows[4].cells[0], content)

# ---------- 五、实验器材 ----------
equipment = [
    "（1）计算机一台：Windows 11，16 GB 内存，可正常访问互联网。",
    "（2）开发工具：Visual Studio Code，安装 Live Server 扩展用于本地预览。",
    "（3）运行环境：Google Chrome 浏览器，用于运行、调试与无头自动化验证。",
    "（4）AI 编程助手：通义灵码 / DeepSeek Harness 编码智能体，用于生成与修改代码。",
    "（5）版本工具：Git 2.56 与 GitHub 账号，远程仓库 reading-notes-v2。",
    "（6）实验源码：reading-notes 目录下的 index.html、style.css、script.js 与 README.md。",
]
fill_section(table.rows[5].cells[0], equipment)

# ---------- 六、实验步骤及操作 ----------
steps = [
    "1. 搭建工作区。在 VS Code 中新建空文件夹 reading-notes，安装并登录 AI 编程插件，确认命令面板与对话窗口可用。",
    "2. 生成页面骨架。向 AI 描述需求：“用 HTML + CSS + 原生 JavaScript 做一个「我的读书笔记」网页，不要用框架……”，生成三个文件；逐行阅读，确认表单字段与表格列符合要求。",
    "3. 实现新建与列表。保存时生成自增 ID 与 ISO 时间戳，新笔记插入数组头部；渲染时按创建时间倒序，内容过长用省略号截断，悬停显示全文。",
    "4. 刷新后默认展示（手册重点）。按操作手册的提示词“每次刷新页面，已建好的读书笔记默认展示”进行优化：在 window 的 load 事件中先 loadNotes() 读取 localStorage，再调用 render() 渲染。读写均加 try/catch，存储损坏时从空列表开始。",
    ("code", "window.addEventListener('load', init);        // 页面加载完成再渲染"),
    ("code", "localStorage.setItem('reading-notes-v1', JSON.stringify(notes));"),
    "5. 编辑、删除与筛选。点击“编辑”把标题与内容替换为输入框，保存时更新 updatedAt；删除前 confirm 二次确认；筛选框按字段过滤，输入即刷新列表。",
    "6. 样式与细节。采用米白背景、墨绿主色与卡片式布局；表格固定列宽，窄屏隐藏时间列；所有用户输入经 escapeHtml() 转义，避免 XSS。",
    "7. 自测。先手工点测全部功能，再用 Chrome Headless 编写断言脚本，覆盖渲染、新增、校验、编辑、筛选、删除与刷新持久化，共 16 项。过程中发现操作列按钮换行、内容列过窄两个问题，分别通过加宽列与 :nth-child 设定列宽修正。",
    "8. 版本管理与交付。git init 后提交全部源码，创建公开仓库 reading-notes-v2 并推送 main 分支；README 记录实验步骤、提示词与运行方式。",
]
fill_section(table.rows[6].cells[0], steps)

# ---------- 八、实验数据及结果分析 ----------
data = [
    "（1）功能验收结果：新建笔记（必填校验、自增 ID、置顶显示）通过；列表展示（7 列、时间格式化、内容省略）通过；关键词筛选（4 种字段范围）通过；行内编辑（保存、取消、Ctrl+Enter、Esc）通过；删除（二次确认、存储同步）通过；刷新持久化（关闭重开数据仍在）通过。",
    "（2）自动化测试：16 项断言全部通过，其中交互 13 项、刷新持久化 3 项。典型输出：初始渲染 3 条、新增后 4 条并置顶、空表单被拦截、编辑保存成功、按标题筛选 1 条、删除后 3 条、刷新后仍有 3 条。",
    "（3）运行效果：页面顶部为“新建笔记”表单，下方为“笔记列表”，支持搜索与字段切换，列表行内提供编辑、删除按钮，整体风格统一，如图 1 所示。",
    ("image", PREVIEW, "图 1  读书笔记系统运行效果"),
    "（4）结果分析：系统在本地浏览器中运行稳定，数据读写均在毫秒级；localStorage 容量约 5 MB，足够个人使用；首屏渲染复杂度为 O(n)，百条以内无卡顿。安全性方面，渲染前统一转义，避免了把笔记内容当作 HTML 执行的风险。",
    "（5）问题与解决：首次渲染时列宽未生效，原因是表头未加类名、table-layout: fixed 下各列被等分，改用 :nth-child 指定列宽后恢复正常；操作列按钮在窄列中换行，加宽到 132 px 并禁止换行后解决；file:// 协议下 localStorage 行为与 http 略有差异，因此推荐用本地服务器打开。",
]
fill_section(table.rows[7].cells[0], data)

# ---------- 九、实验结论 ----------
conclusion = [
    "本实验完成了一个功能完整的读书笔记系统，覆盖新建、展示、筛选、编辑、删除与本地持久化，达到了操作手册的验收要求；16 项自动化断言全部通过，代码已托管在 GitHub 公开仓库（https://github.com/young-elm/reading-notes-v2）。实验说明“AI 生成 + 人工审阅”的开发方式是可行的：AI 负责快速产出，人负责拆解需求、检查边界与验收。系统的不足是数据仅存在单台电脑的浏览器中，换设备或清理缓存后无法恢复，也不支持多人协作。",
]
fill_section(table.rows[8].cells[0], conclusion)

# ---------- 十、总结及心得体会 ----------
summary = [
    "这次实验让我体会到，AI 编程的门槛低但上限取决于提问与验收。第一版代码虽然能跑，但列宽、按钮换行、空表单提示等细节都需要人来发现；提示词写得越具体（字段、交互、验收标准），返工越少。",
    "其次是基础仍然重要。看懂 window.onload、事件委托、localStorage 这些概念，才能判断 AI 生成的代码是否可靠，也才能把“刷新后默认展示”这种一句话需求落到具体的数据流上。",
    "最后是工程习惯。把提示词、运行方式和自测结果写进 README，用 Git 分阶段提交，既方便回溯，也让实验过程可复现。后续我打算补上导入导出与标签分类，把这个小工具真正用起来。",
]
fill_section(table.rows[9].cells[0], summary)

# ---------- 十一、改进建议 ----------
suggestions = [
    "（1）增加后端与账号体系，把笔记存入数据库，实现多设备同步与多人共享。",
    "（2）支持 Markdown 编辑与预览、标签分类、全文搜索高亮，提升记录与检索效率。",
    "（3）增加 JSON / Markdown 导入导出与自动备份，降低 localStorage 被清理导致的数据丢失风险。",
    "（4）补充单元测试与 GitHub Actions 持续集成，把验收清单固化为可重复执行的测试。",
    "（5）将常用提示词模板化，把字段约束、交互细节和验收标准写进模板，减少与 AI 的来回沟通。",
]
fill_section(table.rows[10].cells[0], suggestions)

doc.core_properties.title = "AI 编程：快速打造专属读书笔记系统 实验报告"
doc.core_properties.author = STUDENT
doc.core_properties.subject = COURSE

doc.save(OUTPUT)
print("saved:", os.path.abspath(OUTPUT))
