#!/usr/bin/env python3
"""Static public-surface checks; intentionally not a model or platform test."""

from __future__ import annotations

import argparse
import re
import subprocess
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SKILLS = ("xiaohongshu-carousel-cn", "prompt-workflows-cn")
STYLE_FILE = ROOT / "xiaohongshu-carousel-cn/references/visual-style-library.md"
LAYOUT_FILE = ROOT / "xiaohongshu-carousel-cn/references/layout-library.md"
PALETTE_FILE = ROOT / "xiaohongshu-carousel-cn/references/palette-library.md"
PRESET_FILE = ROOT / "xiaohongshu-carousel-cn/references/preset-router.md"
PROMPT_CARDS_FILE = ROOT / "prompt-workflows-cn/references/prompt-cards.md"
WORKFLOW_FILE = ROOT / "prompt-workflows-cn/references/workflow-library.md"
OUTPUT_TEMPLATE_FILE = ROOT / "xiaohongshu-carousel-cn/references/output-template.md"
QUALITY_GATES_FILE = ROOT / "xiaohongshu-carousel-cn/references/quality-gates.md"
ENGAGEMENT_FILE = ROOT / "xiaohongshu-carousel-cn/references/engagement-design.md"
CARD_LABELS = ("任务", "输入", "判断规则", "输出契约", "交付前检查")
WORKFLOW_STEP_COUNTS = {
    "01": 4,
    "02": 5,
    "03": 6,
    "04": 5,
    "05": 5,
    "06": 5,
    "07": 4,
    "08": 4,
    "09": 8,
    "10": 6,
    "11": 6,
    "12": 6,
}


def text(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def headings(path: Path) -> set[str]:
    return set(re.findall(r"^##\s+\d{2}\s+(.+)$", text(path), re.MULTILINE))


def fail(errors: list[str], message: str) -> None:
    errors.append(message)


def check_frontmatter(errors: list[str]) -> None:
    for name in SKILLS:
        path = ROOT / name / "SKILL.md"
        match = re.match(r"^---\n(.*?)\n---\n", text(path), re.DOTALL)
        if not match:
            fail(errors, f"{path.relative_to(ROOT)}: missing YAML frontmatter")
            continue
        keys = [line.split(":", 1)[0] for line in match.group(1).splitlines() if line.strip()]
        if keys != ["name", "description"]:
            fail(errors, f"{path.relative_to(ROOT)}: frontmatter keys must be name, description; got {keys}")
    if not text(ROOT / "README.md").startswith("# 小红书图文助手\n"):
        fail(errors, "README.md: public display name must be 小红书图文助手")
    if "\n# 小红书图文助手\n" not in text(ROOT / "xiaohongshu-carousel-cn/SKILL.md"):
        fail(errors, "xiaohongshu-carousel-cn/SKILL.md: public H1 must be 小红书图文助手")


def check_links(errors: list[str]) -> None:
    for path in ROOT.rglob("*.md"):
        body = text(path)
        for target in re.findall(r"(?<!!)\[[^]]+\]\(([^)]+)\)", body):
            target = target.split("#", 1)[0].strip("<>")
            if not target or "://" in target or target.startswith("mailto:"):
                continue
            destination = (path.parent / target).resolve()
            if not destination.exists():
                fail(errors, f"{path.relative_to(ROOT)}: missing local link target {target}")


def check_vocab(errors: list[str]) -> None:
    styles = headings(STYLE_FILE)
    layouts = {
        re.sub(r"^\d{2}\s+", "", match.group(1).strip())
        for match in re.finditer(r"^\|\s*([^|]+?)\s*\|", text(LAYOUT_FILE), re.MULTILINE)
        if match.group(1).strip() not in {"布局", "---"}
    }
    palettes = {
        match.group(1).strip()
        for match in re.finditer(r"^\|\s*([^|]+?)\s*\|", text(PALETTE_FILE), re.MULTILINE)
        if match.group(1).strip() not in {"配色", "---"}
    }
    rows = [line for line in text(PRESET_FILE).splitlines() if re.match(r"^\|\s*\d{2}\s+", line)]
    if len(styles) != 15:
        fail(errors, f"visual-style-library: expected 15 styles, got {len(styles)}")
    if len(layouts) != 8:
        fail(errors, f"layout-library: expected 8 layouts, got {len(layouts)}")
    if len(palettes) != 8:
        fail(errors, f"palette-library: expected 8 palettes, got {len(palettes)}")
    if len(rows) != 21:
        fail(errors, f"preset-router: expected 21 preset rows, got {len(rows)}")
    for row in rows:
        cells = [cell.strip() for cell in row.strip("|").split("|")]
        label = cells[0]
        try:
            style, layout, palette = [part.strip() for part in cells[4].split("×")]
        except (IndexError, ValueError):
            fail(errors, f"preset-router: malformed axis tuple for {label}")
            continue
        if style not in styles:
            fail(errors, f"preset-router: {label} style {style!r} is not in the 15-style vocabulary")
        if layout not in layouts:
            fail(errors, f"preset-router: {label} layout {layout!r} is not in the 8-layout vocabulary")
        if palette not in palettes:
            fail(errors, f"preset-router: {label} palette {palette!r} is not in the 8-palette vocabulary")


def numbered_sections(path: Path) -> dict[str, str]:
    body = text(path)
    matches = list(re.finditer(r"^###\s+(\d{2})\s+.+$", body, re.MULTILINE))
    sections: dict[str, str] = {}
    for match in matches:
        following_heading = re.search(r"^#{1,3}\s+", body[match.end() :], re.MULTILINE)
        end = match.end() + following_heading.start() if following_heading else len(body)
        sections[match.group(1)] = body[match.start() : end]
    return sections


def check_prompt_cards_and_workflows(errors: list[str]) -> None:
    cards = numbered_sections(PROMPT_CARDS_FILE)
    expected = {f"{number:02d}" for number in range(1, 25)}
    if set(cards) != expected:
        fail(errors, f"prompt-cards: expected cards 01–24, got {sorted(cards)}")
    for number in sorted(expected & set(cards)):
        card = cards[number]
        for label in CARD_LABELS:
            count = card.count(f"**{label}**")
            if count != 1:
                fail(errors, f"prompt-cards: card {number} must contain **{label}** exactly once, got {count}")

    workflows = numbered_sections(WORKFLOW_FILE)
    expected_workflows = set(WORKFLOW_STEP_COUNTS)
    if set(workflows) != expected_workflows:
        fail(errors, f"workflow-library: expected workflow sections 01–12, got {sorted(workflows)}")
    header = "| 步骤 | 卡 | 输入 | 产物 | 门槛 / 停止条件 |"
    for number, expected_steps in WORKFLOW_STEP_COUNTS.items():
        workflow = workflows.get(number, "")
        if header not in workflow:
            fail(errors, f"workflow-library: workflow {number} missing per-step input/artifact/gate table")
            continue
        rows = [
            line
            for line in workflow.splitlines()
            if re.match(r"^\|\s*\d+\s*\|", line)
        ]
        if len(rows) != expected_steps:
            fail(errors, f"workflow-library: workflow {number} expected {expected_steps} executable steps, got {len(rows)}")
            continue
        for step, row in enumerate(rows, start=1):
            cells = [cell.strip() for cell in row.strip().strip("|").split("|")]
            if len(cells) != 5 or any(not cell for cell in cells):
                fail(errors, f"workflow-library: workflow {number} step {step} has an incomplete input/artifact/gate row")


def check_redaction(errors: list[str]) -> None:
    patterns = {
        r"/Users/[^/\s]+": "personal absolute path",
        r"(?i)authorization:\s*bearer": "authorization header",
        r"(?i)(api[_-]?key|client[_-]?secret|password)\s*[:=]\s*[^<{\s]": "credential-like assignment",
        r"(?i)\bcookie\s*[:=]": "cookie assignment",
        r"\bsk-[A-Za-z0-9_-]{12,}": "API-key-like token",
    }
    tracked = subprocess.run(
        ["git", "ls-files", "-z"],
        cwd=ROOT,
        check=True,
        stdout=subprocess.PIPE,
    ).stdout.split(b"\0")
    for raw_path in tracked:
        if not raw_path:
            continue
        path = ROOT / raw_path.decode("utf-8")
        if not path.exists():
            continue
        if path.suffix not in {".md", ".py", ".yml", ".yaml"}:
            continue
        if path.is_relative_to(ROOT / "tests"):
            continue
        body = text(path)
        for pattern, label in patterns.items():
            if re.search(pattern, body):
                fail(errors, f"{path.relative_to(ROOT)}: possible {label}")


def check_cases_and_install(errors: list[str]) -> None:
    readme = text(ROOT / "README.md")
    required = (
        "## 真实仓库产物",
        "# 小红书图文助手",
        "技术标识：`xiaohongshu-carousel-cn`",
        "15 种风格 × 8 种布局 × 8 套配色",
        "21 个预设",
        "docs/gallery/case-lab/README.md",
        "内页不交空板",
        "这里没有虚构的客户、经验或职场故事。",
        "docs/cases/real-productization.md",
        "docs/cases/prompt-workflows-productization.md",
        "docs/cases/gallery-qa-productization.md",
        "<项目根>/.agents/skills/xiaohongshu-carousel-cn/",
        "~/.codex/skills/xiaohongshu-carousel-cn/",
        "<项目根>/.claude/skills/xiaohongshu-carousel-cn/",
        "~/.claude/skills/xiaohongshu-carousel-cn/",
        "<项目根>/.codebuddy/skills/xiaohongshu-carousel-cn/",
        "WorkBuddy / CodeBuddy CLI（项目级）",
        "Codex 已实际发现本 Skill",
        "仍不写“已支持”",
        "Claude Code 的 T01/T05/T11 在读取 Skill 前因本机 OAuth 失效终止",
        "WorkBuddy 尚未完成新基线正式验证",
    )
    for marker in required:
        if marker not in readme:
            fail(errors, f"README.md: missing required public declaration: {marker}")
    forbidden = ("设计案例", "来源" + "待核", "待" + "核验", "公开运行案例占位")
    for marker in forbidden:
        if marker in readme:
            fail(errors, f"README.md: forbidden reader-facing marker: {marker}")

    filled_case_terms = {
        ROOT / "docs/gallery/case-lab/README.md": (
            "内页必须交付已经填写的教学对象",
            "对象：小红书图文创作者",
            "决定：新增三套高密度视觉",
        ),
        ROOT / "docs/gallery/case-lab/prompts/02-youth-worksheet.md": (
            "对象：小红书图文创作者",
            "完成：七页图文创作包",
        ),
        ROOT / "docs/gallery/case-lab/prompts/04-editorial-workflow.md": (
            "输入：15 风格 · 8 布局 · 8 配色",
            "判断：按读者任务选 21 预设",
        ),
        ROOT / "docs/gallery/case-lab/prompts/06-data-decision-card.md": (
            "决定：新增三套高密度视觉",
            "依据：现有首发偏黄纸与低密度",
        ),
    }
    for path, markers in filled_case_terms.items():
        body = text(path)
        for marker in markers:
            if marker not in body:
                fail(errors, f"{path.relative_to(ROOT)}: missing filled real term: {marker}")


def check_authentic_examples(errors: list[str]) -> None:
    required = {
        ROOT / "README.md": "没有获准公开的真实填写材料时",
        ROOT / "xiaohongshu-carousel-cn/SKILL.md": "可保存对象默认是空白可复用的表",
        OUTPUT_TEMPLATE_FILE: "可保存对象：默认交付一张空白可复用的表",
        QUALITY_GATES_FILE: "没有这类材料时，改用空白可复用模板",
        PRESET_FILE: "没有真实经验时只讲方法，不编造情境或结果",
        PROMPT_CARDS_FILE: "没有这类材料时不补造任何填充内容",
        LAYOUT_FILE: "使用空白模板或字段说明，不编造已填内容",
        ENGAGEMENT_FILE: "默认交付空白工作表、清单、量规、路线、决策规则或字段说明",
        STYLE_FILE: "没有获准公开的真实材料时，只用空白模板、字段结构、步骤或抽象关系",
        ROOT / "docs/gallery/launch/prompts/01.md": "未填写的纸质工作表",
    }
    for path, marker in required.items():
        if marker not in text(path):
            fail(errors, f"{path.relative_to(ROOT)}: missing authentic-example guard: {marker}")

    forbidden = {
        ROOT / "xiaohongshu-carousel-cn/SKILL.md": ("场景或收益", "文字示例"),
        OUTPUT_TEMPLATE_FILE: ("一张已经填写", "场景或收益"),
        PRESET_FILE: ("方法与示例", "→例子→", "场景→", "具体场景", "生成场景"),
        PROMPT_CARDS_FILE: ("常见场景", "触发场景", "示例数据", "日志示例"),
        STYLE_FILE: ("完成度高的工作纸", "生成场景", "假测评场景"),
        ROOT / "docs/gallery/prompts/manifest.md": ("完成度高的四格行动工作纸",),
        ROOT / "docs/gallery/launch/prompts/01.md": ("完成的工作表为中心对象",),
        ROOT / "docs/gallery/launch/rounds/01-r2.md": ("visible completed paper worksheet",),
        ROOT / "docs/gallery/launch/rounds/01-r3.md": ("completed teaching object",),
    }
    for path, markers in forbidden.items():
        body = text(path)
        for marker in markers:
            if marker in body:
                fail(errors, f"{path.relative_to(ROOT)}: unsafe unconditional example wording: {marker}")
    if "没有可核对材料时删除对应入口" not in text(PROMPT_CARDS_FILE):
        fail(errors, "prompt-workflows-cn/references/prompt-cards.md: README card can invent a demo without real material")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--round", type=int, default=1, help="static-check iteration (1–3 only)")
    args = parser.parse_args()
    if not 1 <= args.round <= 3:
        parser.error("--round must be between 1 and 3; this script is not a formal validation loop")

    errors: list[str] = []
    check_frontmatter(errors)
    check_links(errors)
    check_vocab(errors)
    check_prompt_cards_and_workflows(errors)
    check_redaction(errors)
    check_cases_and_install(errors)
    check_authentic_examples(errors)
    if errors:
        print(f"PUBLIC_SURFACE_CHECK_FAILED round={args.round}")
        print("\n".join(f"- {error}" for error in errors))
        return 1
    print(f"PUBLIC_SURFACE_CHECK_PASSED round={args.round}")
    print("checks=yaml,links,vocabulary,prompt-cards,workflows,redaction,case-declarations,installation-copy,authentic-examples")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
