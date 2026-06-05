from __future__ import annotations

import html
import re
from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import HTMLResponse

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"

app = FastAPI(title="RAG 实训工单展示 WebUI")

TICKET_CONFIG = {
    "03": {
        "title": "工单03 PDF 表格解析及检索优化",
        "status": "已真实验证",
        "markdown": ROOT / "工单03_PDF表格解析及检索优化" / "测试" / "测试结果.md",
    },
    "04": {
        "title": "工单04 PDF 图像内容解析及检索优化",
        "status": "已真实验证",
        "markdown": ROOT / "工单04_PDF图像内容解析及检索优化" / "测试" / "测试结果.md",
    },
    "12": {
        "title": "工单12 LightRAG 优化",
        "status": "样例验证",
        "markdown": ROOT / "工单12_LightRAG优化" / "测试" / "测试结果.md",
    },
    "14": {
        "title": "工单14 低质量工业 PDF 解析修复",
        "status": "dry-run / 真实附件诊断验证",
        "markdown": ROOT / "工单14_低质量工业PDF解析修复" / "测试" / "测试结果.md",
    },
    "15": {
        "title": "工单15 技术图纸与文本跨模态检索",
        "status": "已真实验证",
        "markdown": ROOT / "工单15_技术图纸与文本跨模态检索" / "测试" / "测试结果.md",
    },
    "16": {
        "title": "工单16 视觉语言模型调试与微调",
        "status": "合成样本验证",
        "markdown": ROOT / "工单16_视觉语言模型调试与微调" / "测试" / "测试结果.md",
    },
    "17": {
        "title": "工单17 API 并发瓶颈与资源泄漏优化",
        "status": "Mock LLM 压测",
        "markdown": ROOT / "工单17_API并发瓶颈与资源泄漏优化" / "测试" / "测试结果.md",
    },
}


def read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8-sig")


def inline_markup(text: str) -> str:
    escaped = html.escape(text)
    escaped = re.sub(r"`([^`]+)`", r"<code>\1</code>", escaped)
    escaped = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", escaped)
    return escaped


def render_table(block: list[str]) -> str:
    rows = []
    for line in block:
        stripped = line.strip().strip("|")
        cells = [inline_markup(cell.strip()) for cell in stripped.split("|")]
        rows.append(cells)
    if len(rows) < 2:
        return ""
    header = "".join(f"<th>{cell}</th>" for cell in rows[0])
    body_rows = []
    for row in rows[2:]:
        body_rows.append("<tr>" + "".join(f"<td>{cell}</td>" for cell in row) + "</tr>")
    return (
        "<table><thead><tr>"
        + header
        + "</tr></thead><tbody>"
        + "".join(body_rows)
        + "</tbody></table>"
    )


def markdown_to_html(markdown: str) -> str:
    lines = markdown.splitlines()
    html_parts: list[str] = []
    in_code = False
    in_ul = False
    in_ol = False
    table_buffer: list[str] = []

    def flush_lists() -> None:
        nonlocal in_ul, in_ol
        if in_ul:
            html_parts.append("</ul>")
            in_ul = False
        if in_ol:
            html_parts.append("</ol>")
            in_ol = False

    def flush_table() -> None:
        nonlocal table_buffer
        if table_buffer:
            flush_lists()
            html_parts.append(render_table(table_buffer))
            table_buffer = []

    for line in lines:
        stripped = line.rstrip()
        if stripped.startswith("```"):
            flush_table()
            flush_lists()
            if not in_code:
                html_parts.append("<pre><code>")
                in_code = True
            else:
                html_parts.append("</code></pre>")
                in_code = False
            continue
        if in_code:
            html_parts.append(html.escape(stripped))
            continue
        if stripped.startswith("|") and "|" in stripped[1:]:
            table_buffer.append(stripped)
            continue
        flush_table()
        if not stripped:
            flush_lists()
            continue
        if stripped.startswith("<!--") and stripped.endswith("-->"):
            flush_lists()
            continue
        if stripped.startswith("# "):
            flush_lists()
            html_parts.append(f"<h1>{inline_markup(stripped[2:])}</h1>")
            continue
        if stripped.startswith("## "):
            flush_lists()
            html_parts.append(f"<h2>{inline_markup(stripped[3:])}</h2>")
            continue
        if stripped.startswith("### "):
            flush_lists()
            html_parts.append(f"<h3>{inline_markup(stripped[4:])}</h3>")
            continue
        ordered = re.match(r"^\d+\.\s+(.*)$", stripped)
        if ordered:
            if in_ul:
                html_parts.append("</ul>")
                in_ul = False
            if not in_ol:
                html_parts.append("<ol>")
                in_ol = True
            html_parts.append(f"<li>{inline_markup(ordered.group(1))}</li>")
            continue
        if stripped.startswith("- "):
            if in_ol:
                html_parts.append("</ol>")
                in_ol = False
            if not in_ul:
                html_parts.append("<ul>")
                in_ul = True
            html_parts.append(f"<li>{inline_markup(stripped[2:])}</li>")
            continue
        flush_lists()
        html_parts.append(f"<p>{inline_markup(stripped)}</p>")

    flush_table()
    flush_lists()
    if in_code:
        html_parts.append("</code></pre>")
    return "\n".join(html_parts)


def page_shell(title: str, content: str, subtitle: str = "") -> str:
    subtitle_html = f"<p class='subtitle'>{html.escape(subtitle)}</p>" if subtitle else ""
    return f"""<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{html.escape(title)}</title>
  <style>
    :root {{
      --bg: #f5f3ee;
      --card: #fffdf8;
      --ink: #1d1b18;
      --muted: #6e675f;
      --line: #d8d0c6;
      --accent: #8c4f2a;
      --tag: #efe1d1;
    }}
    body {{
      margin: 0;
      font-family: "Segoe UI", "PingFang SC", "Microsoft YaHei", sans-serif;
      background: linear-gradient(180deg, #f3efe8 0%, #f8f6f2 100%);
      color: var(--ink);
    }}
    .wrap {{
      max-width: 1320px;
      margin: 0 auto;
      padding: 8px 12px 20px;
    }}
    .hero {{
      margin-bottom: 10px;
      padding: 10px 14px;
      border: 1px solid var(--line);
      background: var(--card);
      box-shadow: 0 14px 28px rgba(44, 37, 30, 0.06);
    }}
    .subtitle {{
      color: var(--muted);
      margin-top: 4px;
    }}
    .nav {{
      display: flex;
      flex-wrap: wrap;
      gap: 8px;
      margin: 6px 0 0;
    }}
    .nav a, .ticket-card a {{
      color: var(--accent);
      text-decoration: none;
      font-weight: 600;
    }}
    .content {{
      padding: 12px 14px;
      border: 1px solid var(--line);
      background: var(--card);
      box-shadow: 0 14px 28px rgba(44, 37, 30, 0.06);
    }}
    .grid {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(270px, 1fr));
      gap: 16px;
    }}
    .ticket-card {{
      border: 1px solid var(--line);
      padding: 14px;
      background: #fffaf3;
    }}
    .badge {{
      display: inline-block;
      margin-bottom: 8px;
      padding: 4px 8px;
      background: var(--tag);
      color: var(--accent);
      font-size: 12px;
      font-weight: 700;
    }}
    h1, h2, h3 {{
      margin-top: 0.15em;
      margin-bottom: 0.45em;
    }}
    p, li {{
      line-height: 1.5;
    }}
    code {{
      padding: 2px 6px;
      background: #f1ebe2;
      border-radius: 4px;
      font-family: Consolas, monospace;
    }}
    pre {{
      overflow: auto;
      padding: 14px;
      background: #1f1f1f;
      color: #f6f6f6;
      border-radius: 8px;
    }}
    table {{
      width: 100%;
      border-collapse: collapse;
      margin: 12px 0;
      font-size: 13px;
    }}
    th, td {{
      border: 1px solid var(--line);
      padding: 8px 10px;
      vertical-align: top;
      text-align: left;
    }}
    th {{
      background: #f1e7da;
    }}
  </style>
</head>
<body>
  <div class="wrap">
    <section class="hero">
      <h1>{html.escape(title)}</h1>
      {subtitle_html}
      <div class="nav">
        <a href="/">首页</a>
        <a href="/preview/readme">README 预览</a>
        <a href="/audit">工单对照审核表</a>
        <a href="/ticket/03">工单03</a>
        <a href="/ticket/04">工单04</a>
        <a href="/ticket/12">工单12</a>
        <a href="/ticket/14">工单14</a>
        <a href="/ticket/15">工单15</a>
        <a href="/ticket/16">工单16</a>
        <a href="/ticket/17">工单17</a>
      </div>
    </section>
    <section class="content">
      {content}
    </section>
  </div>
</body>
</html>"""


@app.get("/", response_class=HTMLResponse)
def home() -> str:
    cards = []
    for ticket, config in TICKET_CONFIG.items():
        cards.append(
            "<article class='ticket-card'>"
            f"<div class='badge'>{html.escape(config['status'])}</div>"
            f"<h3>{html.escape(config['title'])}</h3>"
            f"<p>来源文件：<code>{html.escape(str(config['markdown'].relative_to(ROOT)))}</code></p>"
            f"<a href='/ticket/{ticket}'>查看测试结果预览</a>"
            "</article>"
        )
    subtitle = "本 WebUI 只读取仓库中的真实 Markdown 文件，用于上交展示和测试证据导航。"
    return page_shell("RAG 实训工单展示", "<div class='grid'>" + "".join(cards) + "</div>", subtitle)


@app.get("/preview/readme", response_class=HTMLResponse)
def preview_readme() -> str:
    body = markdown_to_html(read_text(ROOT / "README.md"))
    return page_shell("README Markdown 预览", body, "渲染自仓库根目录 README.md")


@app.get("/preview/compileall", response_class=HTMLResponse)
def preview_compileall() -> str:
    path = DOCS / "编译检查结果.md"
    body = markdown_to_html(read_text(path)) if path.exists() else "<p>编译检查结果尚未生成。</p>"
    return page_shell("compileall 检查结果预览", body, "渲染自 docs/编译检查结果.md")


@app.get("/audit", response_class=HTMLResponse)
def preview_audit() -> str:
    path = DOCS / "工单对照审核表.md"
    body = markdown_to_html(read_text(path)) if path.exists() else "<p>审核表尚未生成。</p>"
    return page_shell("工单对照审核表预览", body, "渲染自 docs/工单对照审核表.md")


@app.get("/ticket/{ticket_id}", response_class=HTMLResponse)
def ticket_page(ticket_id: str) -> str:
    config = TICKET_CONFIG[ticket_id]
    markdown = read_text(config["markdown"])
    status_badge = f"<div class='badge'>{html.escape(config['status'])}</div>"
    body = status_badge + markdown_to_html(markdown)
    subtitle = f"渲染自 {config['markdown'].relative_to(ROOT)}"
    return page_shell(config["title"], body, subtitle)
