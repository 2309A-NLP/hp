from __future__ import annotations

import shutil
import subprocess
import sys
import textwrap
from dataclasses import dataclass
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


ROOT = Path(__file__).resolve().parents[1]
SCREENSHOT_DIR = ROOT / "docs" / "generated_evidence"

TICKET_SCREENSHOT_TARGETS: dict[str, Path] = {}

README_PATH = ROOT / "README.md"
CHECKLIST_PATH = ROOT / "docs" / "上交检查清单.md"

FONT_CANDIDATES = [
    Path(r"C:\Windows\Fonts\msyh.ttc"),
    Path(r"C:\Windows\Fonts\msyhbd.ttc"),
    Path(r"C:\Windows\Fonts\simhei.ttf"),
    Path(r"C:\Windows\Fonts\arial.ttf"),
]

MONO_FONT_CANDIDATES = [
    Path(r"C:\Windows\Fonts\msyh.ttc"),
    Path(r"C:\Windows\Fonts\consola.ttf"),
    Path(r"C:\Windows\Fonts\cour.ttf"),
]


@dataclass(frozen=True)
class Theme:
    background: str
    panel: str
    title: str
    subtitle: str
    body: str
    accent: str


DOC_THEME = Theme(
    background="#eef3f8",
    panel="#ffffff",
    title="#1a2a3a",
    subtitle="#41566d",
    body="#24384a",
    accent="#2c7be5",
)

TERMINAL_THEME = Theme(
    background="#0c1016",
    panel="#111827",
    title="#e5f4ff",
    subtitle="#88a3bf",
    body="#d5e7ff",
    accent="#4ade80",
)


def load_font(size: int, *, mono: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = MONO_FONT_CANDIDATES if mono else FONT_CANDIDATES
    for candidate in candidates:
        if candidate.exists():
            return ImageFont.truetype(str(candidate), size=size)
    return ImageFont.load_default()


TITLE_FONT = load_font(34)
SUBTITLE_FONT = load_font(18)
BODY_FONT = load_font(22, mono=False)
MONO_FONT = load_font(22, mono=True)


def wrap_text(draw: ImageDraw.ImageDraw, text: str, font: ImageFont.ImageFont, width: int) -> list[str]:
    if not text:
        return [""]
    wrapped: list[str] = []
    for raw_line in text.splitlines():
        if not raw_line:
            wrapped.append("")
            continue
        current = ""
        for char in raw_line:
            probe = current + char
            if draw.textlength(probe, font=font) <= width or not current:
                current = probe
            else:
                wrapped.append(current)
                current = char
        wrapped.append(current)
    return wrapped


def render_capture(
    *,
    title: str,
    subtitle: str,
    sections: list[tuple[str, list[str]]],
    output_path: Path,
    theme: Theme,
    mono: bool = False,
) -> None:
    SCREENSHOT_DIR.mkdir(parents=True, exist_ok=True)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    font = MONO_FONT if mono else BODY_FONT
    width = 1600
    margin = 48
    section_gap = 28
    content_width = width - margin * 2 - 36

    probe = Image.new("RGB", (width, 10), color=theme.background)
    draw = ImageDraw.Draw(probe)

    title_height = draw.textbbox((0, 0), title, font=TITLE_FONT)[3] + 8
    subtitle_lines = wrap_text(draw, subtitle, SUBTITLE_FONT, content_width)
    subtitle_height = len(subtitle_lines) * 28 + 12

    rendered_sections: list[tuple[str, list[str]]] = []
    total_body_height = 0
    for section_title, lines in sections:
        wrapped_lines: list[str] = []
        for line in lines:
            wrapped_lines.extend(wrap_text(draw, line, font, content_width))
        rendered_sections.append((section_title, wrapped_lines))
        section_title_height = draw.textbbox((0, 0), section_title, font=SUBTITLE_FONT)[3] + 10
        body_height = len(wrapped_lines) * 30 + 12
        total_body_height += section_title_height + body_height + section_gap

    height = margin * 2 + title_height + subtitle_height + total_body_height + 36
    image = Image.new("RGB", (width, height), color=theme.background)
    draw = ImageDraw.Draw(image)

    draw.rounded_rectangle(
        (24, 24, width - 24, height - 24),
        radius=26,
        fill=theme.panel,
        outline=theme.accent,
        width=3,
    )

    x = margin
    y = margin
    draw.text((x, y), title, font=TITLE_FONT, fill=theme.title)
    y += title_height
    for line in subtitle_lines:
        draw.text((x, y), line, font=SUBTITLE_FONT, fill=theme.subtitle)
        y += 28
    y += 16

    for section_title, wrapped_lines in rendered_sections:
        draw.text((x, y), section_title, font=SUBTITLE_FONT, fill=theme.accent)
        y += draw.textbbox((0, 0), section_title, font=SUBTITLE_FONT)[3] + 10
        for line in wrapped_lines:
            draw.text((x, y), line, font=font, fill=theme.body)
            y += 30
        y += section_gap

    image.save(output_path)


def run_command(command: list[str]) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        command,
        cwd=ROOT,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=False,
    )


def read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def extract_heading_block(path: Path, heading: str, *, stop_headings: tuple[str, ...] = ("## ",), max_lines: int = 28) -> list[str]:
    text = read_text(path)
    start = text.find(heading)
    if start < 0:
        return [f"未找到标题：{heading}"]
    block = text[start:].splitlines()
    lines: list[str] = []
    first = True
    for line in block:
        if not first and any(line.startswith(marker) for marker in stop_headings):
            break
        first = False
        lines.append(line)
        if len(lines) >= max_lines:
            break
    return lines


def extract_query_excerpt(path: Path, *, heading: str = "## 真实 Milvus 联调", max_lines: int = 26) -> list[str]:
    lines = extract_heading_block(path, heading, max_lines=120)
    kept: list[str] = []
    query_count = 0
    for line in lines:
        kept.append(line)
        if line.startswith("### 查询语句："):
            query_count += 1
        if query_count >= 2 and line.startswith("## 当前限制"):
            kept.pop()
            break
        if query_count >= 2 and len(kept) >= max_lines:
            break
    return kept[:max_lines]


def trim_compileall_output(stdout: str) -> list[str]:
    lines = stdout.splitlines()
    return lines[:16]


def extract_ticket_summary_lines(path: Path, *, topk_limit: int = 3) -> list[str]:
    lines = read_text(path).splitlines()
    kept: list[str] = []
    topk_seen = 0
    query_started = False
    for line in lines:
        if line.startswith("- 验证时间：") or line.startswith("- Milvus host：") or line.startswith("- Collection：") or line.startswith("- 写入条数：") or line.startswith("- 运行命令："):
            kept.append(line)
        elif line.startswith("### 查询语句：") and not query_started:
            kept.append(line)
            query_started = True
        elif query_started and line.startswith("- Top") and topk_seen < topk_limit:
            kept.append(line)
            topk_seen += 1
        if query_started and topk_seen >= topk_limit:
            break
    return kept or ["未提取到结构化摘要。"]


def build_validation_sections() -> list[tuple[str, list[str]]]:
    command = [sys.executable, "scripts/run_milvus_validation.py"]
    result = run_command(command)
    summary_lines = [
        f"command: {' '.join(command)}",
        f"exit_code: {result.returncode}",
        "status: validation passed" if result.returncode == 0 else "status: validation failed",
        "",
    ] + result.stdout.splitlines()

    sections = [("Validation Output", summary_lines)]
    for label, rel_path in [
        ("工单03 摘要", Path("工单03_PDF表格解析及检索优化/测试/测试结果.md")),
        ("工单04 摘要", Path("工单04_PDF图像内容解析及检索优化/测试/测试结果.md")),
        ("工单15 摘要", Path("工单15_技术图纸与文本跨模态检索/测试/测试结果.md")),
    ]:
        excerpt = extract_ticket_summary_lines(ROOT / rel_path, topk_limit=3)
        sections.append((label, excerpt))
    return sections


def write_images() -> None:
    SCREENSHOT_DIR.mkdir(parents=True, exist_ok=True)

    root_items = sorted(path.name + ("/" if path.is_dir() else "") for path in ROOT.iterdir())
    render_capture(
        title="00 Project Structure",
        subtitle=f"Source: {ROOT}",
        sections=[
            ("Root Listing", root_items),
        ],
        output_path=SCREENSHOT_DIR / "00_project_structure.png",
        theme=DOC_THEME,
    )

    render_capture(
        title="01 README Overview",
        subtitle="Source: README.md / 验收状态总览表 / 辅助证据图",
        sections=[
            ("README Excerpt", extract_heading_block(README_PATH, "## 验收状态总览表", max_lines=18)),
        ],
        output_path=SCREENSHOT_DIR / "01_readme_overview.png",
        theme=DOC_THEME,
    )

    docker_result = run_command(["docker", "ps"])
    render_capture(
        title="02 docker ps",
        subtitle="Source: docker ps / 辅助证据图，不作为正式人工截图",
        sections=[
            ("Command", ["command: docker ps", f"exit_code: {docker_result.returncode}"]),
            ("stdout", docker_result.stdout.splitlines() or ["<empty>"]),
            ("stderr", docker_result.stderr.splitlines() or ["<empty>"]),
        ],
        output_path=SCREENSHOT_DIR / "02_milvus_docker_ps.png",
        theme=TERMINAL_THEME,
        mono=True,
    )

    render_capture(
        title="03 Milvus Validation",
        subtitle="Source: python scripts/run_milvus_validation.py + 工单03/04/15 测试结果摘录 / 辅助证据图",
        sections=build_validation_sections(),
        output_path=SCREENSHOT_DIR / "03_milvus_validation_success.png",
        theme=TERMINAL_THEME,
        mono=True,
    )

    for filename, rel_path, label in [
        ("04_ticket03_topk_result.png", Path("工单03_PDF表格解析及检索优化/测试/测试结果.md"), "工单03 测试结果"),
        ("05_ticket04_topk_result.png", Path("工单04_PDF图像内容解析及检索优化/测试/测试结果.md"), "工单04 测试结果"),
        ("06_ticket15_topk_result.png", Path("工单15_技术图纸与文本跨模态检索/测试/测试结果.md"), "工单15 测试结果"),
    ]:
        render_capture(
            title=filename.split("_", 1)[1].replace(".png", "").replace("_", " ").title(),
            subtitle=f"Source: {rel_path.as_posix()} / 辅助证据图",
            sections=[(label, extract_query_excerpt(ROOT / rel_path, heading="## 真实 Milvus 联调", max_lines=24))],
            output_path=SCREENSHOT_DIR / filename,
            theme=DOC_THEME,
        )

    render_capture(
        title="07 Ticket17 Load Test",
        subtitle="Source: 工单17 测试结果.md / Mock LLM 压测结果 / 辅助证据图",
        sections=[
            ("工单17 测试结果", extract_heading_block(ROOT / "工单17_API并发瓶颈与资源泄漏优化/测试/测试结果.md", "## 本次验证结论", max_lines=22)),
            ("当前限制", extract_heading_block(ROOT / "工单17_API并发瓶颈与资源泄漏优化/测试/测试结果.md", "## 当前限制", max_lines=10)),
        ],
        output_path=SCREENSHOT_DIR / "07_ticket17_load_test_p95.png",
        theme=DOC_THEME,
    )

    compile_result = run_command([sys.executable, "-m", "compileall", "."])
    render_capture(
        title="08 compileall",
        subtitle="Source: python -m compileall . / 辅助证据图，不作为正式人工截图",
        sections=[
            (
                "Command",
                [
                    "command: python -m compileall .",
                    f"exit_code: {compile_result.returncode}",
                    "status: compileall finished without syntax errors" if compile_result.returncode == 0 else "status: compileall failed",
                ],
            ),
            ("stdout", trim_compileall_output(compile_result.stdout)),
            ("stderr", compile_result.stderr.splitlines() or ["<empty>"]),
        ],
        output_path=SCREENSHOT_DIR / "08_compileall_success.png",
        theme=TERMINAL_THEME,
        mono=True,
    )

    for source_name, target_path in TICKET_SCREENSHOT_TARGETS.items():
        target_path.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(SCREENSHOT_DIR / source_name, target_path)


def main() -> None:
    write_images()
    for test_image in SCREENSHOT_DIR.glob("zz_test*.png"):
        test_image.unlink(missing_ok=True)
    print(f"auxiliary evidence images generated under: {SCREENSHOT_DIR}")


if __name__ == "__main__":
    main()
