#!/usr/bin/env python3
"""Offline, reproducible validation and packaging for the public v1.0.0 Skills.

This script deliberately has no model, network, account, or runner integration.
It validates the public source tree, builds only the two allow-listed Skill archives,
and rejects private-run traces from both source and release snapshots.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path


VERSION = "1.0.0"
SKILL_CREATOR_VALIDATOR = (
    Path.home() / ".codex/skills/.system/skill-creator/scripts/quick_validate.py"
)
TEXT_SUFFIXES = {".md", ".txt", ".json", ".yml", ".yaml"}
FORBIDDEN_PATH_PARTS = {
    ".git", "runs", "raw", "raw-output", "audit", "private", "baseline-snapshots",
    "round-identity-snapshots", "canary-evidence", "fixtures", "scorecard",
}
FORBIDDEN_TEXT = (
    re.compile(r"/(?:Users|private|var/folders)/", re.I),
    re.compile(r"(?:api[_-]?key|client[_-]?secret|authorization|bearer)\s*[:=]\s*[^<\s]", re.I),
    re.compile(r"(?:raw-output|executor-events|access-audit|tool-audit|baseline-snapshots)", re.I),
)
MARKDOWN_LINK = re.compile(r"!?\[[^\]]*\]\(([^)\s]+)(?:\s+[^)]*)?\)")
IMAGE_LINK = re.compile(r"!\[[^\]]*\]\(([^)\s]+)(?:\s+[^)]*)?\)")
AUTHENTIC_EXAMPLE_REQUIRED = {
    "README.md": "没有获准公开的真实填写材料时",
    "xiaohongshu-carousel-cn/SKILL.md": "可保存对象默认是空白可复用的表",
    "xiaohongshu-carousel-cn/references/output-template.md": "可保存对象：默认交付一张空白可复用的表",
    "xiaohongshu-carousel-cn/references/quality-gates.md": "没有这类材料时，改用空白可复用模板",
    "xiaohongshu-carousel-cn/references/preset-router.md": "没有真实经验时只讲方法，不编造情境或结果",
    "prompt-workflows-cn/references/prompt-cards.md": (
        "没有这类材料时不补造任何填充内容",
        "没有可核对材料时删除对应入口",
    ),
    "xiaohongshu-carousel-cn/references/visual-style-library.md": "没有获准公开的真实材料时，只用空白模板、字段结构、步骤或抽象关系",
}
AUTHENTIC_EXAMPLE_FORBIDDEN = {
    "xiaohongshu-carousel-cn/SKILL.md": ("场景或收益", "文字示例"),
    "xiaohongshu-carousel-cn/references/output-template.md": ("一张已经填写", "场景或收益"),
    "xiaohongshu-carousel-cn/references/preset-router.md": ("方法与示例", "→例子→", "场景→", "具体场景", "生成场景"),
    "prompt-workflows-cn/references/prompt-cards.md": ("常见场景", "触发场景", "示例数据", "日志示例"),
    "xiaohongshu-carousel-cn/references/visual-style-library.md": ("完成度高的工作纸", "生成场景", "假测评场景"),
    "docs/gallery/prompts/manifest.md": ("完成度高的四格行动工作纸",),
    "docs/gallery/launch/prompts/01.md": ("完成的工作表为中心对象",),
    "docs/gallery/launch/rounds/01-r2.md": ("visible completed paper worksheet",),
    "docs/gallery/launch/rounds/01-r3.md": ("completed teaching object",),
}


class Validation:
    def __init__(self) -> None:
        self.failures: list[str] = []
        self.passes: list[str] = []

    def check(self, condition: bool, name: str, detail: str = "") -> None:
        message = f"{name}{': ' + detail if detail else ''}"
        if condition:
            self.passes.append(message)
        else:
            self.failures.append(message)

    def require(self) -> None:
        if self.failures:
            for failure in self.failures:
                print(f"FAIL {failure}")
            raise SystemExit(1)
        for passed in self.passes:
            print(f"PASS {passed}")


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def regular_files(root: Path) -> list[Path]:
    return sorted(path for path in root.rglob("*") if path.is_file() and not path.is_symlink())


def symlinks_in(root: Path) -> list[Path]:
    if root.is_symlink():
        return [root]
    return sorted(path for path in root.rglob("*") if path.is_symlink())


def load_contract(root: Path) -> dict:
    return json.loads((root / "release/release-allowlist.json").read_text(encoding="utf-8"))


def validate_frontmatter(root: Path, check: Validation) -> None:
    for skill_dir in ("xiaohongshu-carousel-cn", "prompt-workflows-cn"):
        path = root / skill_dir / "SKILL.md"
        text = path.read_text(encoding="utf-8")
        match = re.match(r"\A---\n(.*?)\n---\n", text, flags=re.S)
        check.check(match is not None, "yaml-frontmatter", str(path.relative_to(root)))
        if not match:
            continue
        pairs = [line for line in match.group(1).splitlines() if line.strip()]
        keys = [line.split(":", 1)[0].strip() for line in pairs if ":" in line]
        check.check(
            keys == ["name", "description"],
            "yaml-only-name-description",
            f"{path.relative_to(root)} has {keys}",
        )
        check.check(
            f"name: {skill_dir}" in pairs,
            "yaml-name-matches-directory",
            skill_dir,
        )
    readme_text = (root / "README.md").read_text(encoding="utf-8")
    skill_text = (root / "xiaohongshu-carousel-cn/SKILL.md").read_text(encoding="utf-8")
    check.check(readme_text.startswith("# 小红书图文助手\n"), "public-display-name-readme")
    check.check("\n# 小红书图文助手\n" in skill_text, "public-display-name-skill")
    check.check("技术标识：`xiaohongshu-carousel-cn`" in readme_text, "public-technical-name-disclosure")


def validate_skill_creator(root: Path, check: Validation) -> None:
    check.check(SKILL_CREATOR_VALIDATOR.is_file(), "skill-creator-validator-present")
    if not SKILL_CREATOR_VALIDATOR.is_file():
        return
    for skill_dir in ("xiaohongshu-carousel-cn", "prompt-workflows-cn"):
        # macOS ships PyYAML with its system Python in this environment; use the
        # first interpreter that can actually run the bundled validator.
        interpreter = next(
            (
                candidate
                for candidate in (Path("/usr/bin/python3"), Path(sys.executable))
                if candidate.is_file()
                and subprocess.run(
                    [str(candidate), "-c", "import yaml"],
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                    check=False,
                ).returncode
                == 0
            ),
            None,
        )
        check.check(interpreter is not None, "skill-creator-validator-python")
        if interpreter is None:
            return
        result = subprocess.run(
            [str(interpreter), str(SKILL_CREATOR_VALIDATOR), str(root / skill_dir)],
            text=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            check=False,
        )
        check.check(
            result.returncode == 0,
            "skill-creator-quick-validate",
            f"{skill_dir}: {result.stdout.strip()[:240]}",
        )


def style_vocabulary(root: Path) -> set[str]:
    text = (root / "xiaohongshu-carousel-cn/references/visual-style-library.md").read_text(encoding="utf-8")
    return set(re.findall(r"^##\s+\d{2}\s+(.+?)\s*$", text, flags=re.M))


def table_vocabulary(path: Path, label: str) -> set[str]:
    lines = path.read_text(encoding="utf-8").splitlines()
    header_index = next((index for index, line in enumerate(lines) if line.startswith(f"| {label} |")), None)
    if header_index is None:
        return set()
    values: set[str] = set()
    for line in lines[header_index + 2 :]:
        if not line.startswith("|"):
            break
        value = line.strip().strip("|").split("|", 1)[0].strip()
        values.add(re.sub(r"^\d{2}\s+", "", value))
    return values


def valid_preset_axes(axes: str, styles: set[str], layouts: set[str], palettes: set[str]) -> bool:
    parts = [part.strip() for part in axes.split("×")]
    return len(parts) == 3 and parts[0] in styles and parts[1] in layouts and parts[2] in palettes


def validate_preset_router(root: Path, check: Validation) -> None:
    path = root / "xiaohongshu-carousel-cn/references/preset-router.md"
    lines = path.read_text(encoding="utf-8").splitlines()
    header_index = next((i for i, line in enumerate(lines) if line.startswith("| 预设 |")), None)
    check.check(header_index is not None, "preset-table-present")
    if header_index is None:
        return
    header = lines[header_index]
    check.check("风格 × 布局 × 配色" in header, "preset-three-axis-header")
    styles = style_vocabulary(root)
    layouts = table_vocabulary(root / "xiaohongshu-carousel-cn/references/layout-library.md", "布局")
    palettes = table_vocabulary(root / "xiaohongshu-carousel-cn/references/palette-library.md", "配色")
    check.check(len(styles) == 15, "style-vocabulary-count", f"found={len(styles)}")
    check.check(len(layouts) == 8, "layout-vocabulary-count", f"found={len(layouts)}")
    check.check(len(palettes) == 8, "palette-vocabulary-count", f"found={len(palettes)}")
    rows: list[list[str]] = []
    for line in lines[header_index + 2 :]:
        if not line.startswith("|"):
            break
        cells = [item.strip() for item in line.strip().strip("|").split("|")]
        if cells and re.match(r"\d{2}\s", cells[0]):
            rows.append(cells)
    check.check(len(rows) == 21, "preset-count", f"found={len(rows)}")
    for index, cells in enumerate(rows, start=1):
        axes = cells[4] if len(cells) > 4 else ""
        parts = [part.strip() for part in axes.split("×")]
        check.check(len(parts) == 3, "preset-three-axis-shape", f"{index:02d}: {axes}")
        if len(parts) == 3:
            check.check(parts[0] in styles, "preset-style-member", f"{index:02d}: {parts[0]}")
            check.check(parts[1] in layouts, "preset-layout-member", f"{index:02d}: {parts[1]}")
            check.check(parts[2] in palettes, "preset-palette-member", f"{index:02d}: {parts[2]}")


def resolve_markdown_target(source: Path, target: str) -> Path | None:
    target = target.strip("<>")
    if target.startswith(("http://", "https://", "mailto:", "#")):
        return None
    clean = target.split("#", 1)[0].split("?", 1)[0]
    if not clean:
        return None
    return (source.parent / clean).resolve()


def validate_markdown(root: Path, check: Validation) -> None:
    markdown_files = sorted(root.rglob("*.md"))
    for source in markdown_files:
        if ".git" in source.parts:
            continue
        text = source.read_text(encoding="utf-8")
        for target in MARKDOWN_LINK.findall(text):
            resolved = resolve_markdown_target(source, target)
            if resolved is not None:
                check.check(
                    resolved.exists()
                    and (resolved == root.resolve() or root.resolve() in resolved.parents),
                    "markdown-link-target",
                    f"{source.relative_to(root)} -> {target}",
                )
    readme = root / "README.md"
    check.check("[MIT](LICENSE)" in readme.read_text(encoding="utf-8"), "readme-license-link")
    check.check((root / "LICENSE").read_text(encoding="utf-8").startswith("MIT License"), "mit-license")


def image_dimensions(path: Path) -> tuple[int, int] | None:
    result = subprocess.run(
        ["sips", "-g", "pixelWidth", "-g", "pixelHeight", str(path)],
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=False,
    )
    if result.returncode != 0:
        return None
    width = re.search(r"pixelWidth:\s*(\d+)", result.stdout)
    height = re.search(r"pixelHeight:\s*(\d+)", result.stdout)
    return (int(width.group(1)), int(height.group(1))) if width and height else None


def manifest_hashes(root: Path, manifest_path: str) -> dict[str, str]:
    text = (root / manifest_path).read_text(encoding="utf-8")
    return dict(re.findall(r"\|\s*([a-z]+/[^|]+\.png)\s*\|\s*([a-f0-9]{64})\s*\|", text))


def safe_relative_file(root: Path, declared_path: object) -> Path | None:
    if not isinstance(declared_path, str) or not declared_path or Path(declared_path).is_absolute():
        return None
    candidate = root / declared_path
    if candidate.is_symlink() or not candidate.is_file():
        return None
    resolved = candidate.resolve()
    return candidate if root.resolve() in resolved.parents else None


def launch_entry_shape_issues(entry: object) -> list[str]:
    if not isinstance(entry, dict):
        return ["entry-not-object"]
    issues: list[str] = []
    if not isinstance(entry.get("id"), str) or not entry["id"]:
        issues.append("id")
    for variant in ("final", "public_webp", "thumbnail"):
        artifact = entry.get(variant)
        if not isinstance(artifact, dict):
            issues.append(variant)
            continue
        for key in ("path", "sha256", "width", "height", "bytes", "status"):
            if key not in artifact:
                issues.append(f"{variant}.{key}")
    return issues


def validate_launch_artifact(root: Path, asset_id: str, variant: str, artifact: dict, check: Validation) -> str | None:
    label = f"{asset_id}:{variant}"
    declared_path = artifact.get("path")
    file_path = safe_relative_file(root, declared_path)
    check.check(file_path is not None, "launch-artifact-path", label)
    if file_path is None:
        return None
    if variant == "public_webp":
        check.check(file_path.suffix.lower() == ".webp", "launch-public-webp-extension", label)
    expected_hash = artifact.get("sha256")
    check.check(isinstance(expected_hash, str) and re.fullmatch(r"[a-f0-9]{64}", expected_hash or "") is not None, "launch-artifact-sha-shape", label)
    check.check(expected_hash == sha256(file_path), "launch-artifact-sha256", label)
    dimensions = image_dimensions(file_path)
    expected_dimensions = (artifact.get("width"), artifact.get("height"))
    check.check(dimensions is not None, "launch-artifact-readable", label)
    check.check(dimensions is not None and dimensions[0] * 4 == dimensions[1] * 3, "launch-artifact-3-by-4", label)
    check.check(dimensions == expected_dimensions, "launch-artifact-declared-dimensions", label)
    check.check(file_path.stat().st_size == artifact.get("bytes"), "launch-artifact-declared-bytes", label)
    check.check(artifact.get("status") == "READY_FOR_HUMAN_REVIEW", "launch-artifact-status", label)
    return str(declared_path)


def case_lab_entry_shape_issues(entry: object) -> list[str]:
    if not isinstance(entry, dict):
        return ["entry-not-object"]
    issues: list[str] = []
    if not isinstance(entry.get("id"), str) or not entry["id"]:
        issues.append("id")
    for variant in ("original", "final", "public_webp", "thumbnail", "preview"):
        artifact = entry.get(variant)
        if not isinstance(artifact, dict):
            issues.append(variant)
            continue
        for key in ("path", "sha256", "width", "height", "bytes"):
            if key not in artifact:
                issues.append(f"{variant}.{key}")
    return issues


def validate_case_lab_artifact(
    root: Path,
    asset_id: str,
    variant: str,
    artifact: dict,
    check: Validation,
) -> str | None:
    label = f"{asset_id}:{variant}"
    declared_path = artifact.get("path")
    file_path = safe_relative_file(root, declared_path)
    check.check(file_path is not None, "case-lab-artifact-path", label)
    if file_path is None:
        return None
    if variant == "public_webp":
        check.check(file_path.suffix.lower() == ".webp", "case-lab-public-webp-extension", label)
    expected_hash = artifact.get("sha256")
    check.check(
        isinstance(expected_hash, str) and re.fullmatch(r"[a-f0-9]{64}", expected_hash or "") is not None,
        "case-lab-artifact-sha-shape",
        label,
    )
    check.check(expected_hash == sha256(file_path), "case-lab-artifact-sha256", label)
    dimensions = image_dimensions(file_path)
    expected_dimensions = (artifact.get("width"), artifact.get("height"))
    check.check(dimensions is not None, "case-lab-artifact-readable", label)
    if variant != "original":
        check.check(
            dimensions is not None and dimensions[0] * 4 == dimensions[1] * 3,
            "case-lab-artifact-3-by-4",
            label,
        )
    check.check(dimensions == expected_dimensions, "case-lab-artifact-declared-dimensions", label)
    check.check(file_path.stat().st_size == artifact.get("bytes"), "case-lab-artifact-declared-bytes", label)
    return str(declared_path)


def validate_images(root: Path, contract: dict, check: Validation) -> None:
    gallery = contract["gallery"]
    expected_hashes = manifest_hashes(root, gallery["legacy_manifest"])
    check.check(len(expected_hashes) == gallery["legacy_count"], "legacy-image-manifest-hash-count", f"found={len(expected_hashes)}")
    for relative, expected in sorted(expected_hashes.items()):
        image = root / "docs/gallery" / relative
        dimensions = image_dimensions(image) if image.is_file() else None
        check.check(image.is_file() and not image.is_symlink(), "legacy-image-present", relative)
        check.check(dimensions is not None and dimensions[0] * 4 == dimensions[1] * 3, "legacy-image-3-by-4", relative)
        check.check(image.is_file() and not image.is_symlink() and sha256(image) == expected, "legacy-image-sha256", relative)

    launch_path = root / gallery["launch_manifest"]
    check.check(launch_path.is_file() and not launch_path.is_symlink(), "launch-manifest-present", gallery["launch_manifest"])
    if not launch_path.is_file() or launch_path.is_symlink():
        return
    try:
        launch_manifest = json.loads(launch_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as error:
        check.check(False, "launch-manifest-json", str(error))
        return
    check.check(launch_manifest.get("schema_version") == gallery["launch_schema_version"], "launch-manifest-schema")
    assets = launch_manifest.get("assets")
    check.check(isinstance(assets, list) and len(assets) == gallery["launch_count"], "launch-manifest-count", f"found={len(assets) if isinstance(assets, list) else 'non-list'}")
    if not isinstance(assets, list) or len(assets) != gallery["launch_count"]:
        return
    launch_finals: list[str] = []
    launch_webps: list[str] = []
    launch_thumbnails: list[str] = []
    for entry in assets:
        issues = launch_entry_shape_issues(entry)
        asset_id = entry.get("id", "<missing>") if isinstance(entry, dict) else "<non-object>"
        check.check(not issues, "launch-entry-shape", f"{asset_id}: {', '.join(issues)}")
        if issues:
            continue
        launch_finals.append(validate_launch_artifact(root, asset_id, "final", entry["final"], check) or "")
        launch_webps.append(validate_launch_artifact(root, asset_id, "public_webp", entry["public_webp"], check) or "")
        launch_thumbnails.append(validate_launch_artifact(root, asset_id, "thumbnail", entry["thumbnail"], check) or "")
    check.check(len(set(launch_finals)) == gallery["launch_count"], "launch-final-paths-unique")
    check.check(len(set(launch_webps)) == gallery["launch_count"], "launch-webp-paths-unique")
    check.check(len(set(launch_thumbnails)) == gallery["launch_count"], "launch-thumbnail-paths-unique")

    case_lab_path = root / gallery["case_lab_manifest"]
    check.check(
        case_lab_path.is_file() and not case_lab_path.is_symlink(),
        "case-lab-manifest-present",
        gallery["case_lab_manifest"],
    )
    if not case_lab_path.is_file() or case_lab_path.is_symlink():
        return
    try:
        case_lab_manifest = json.loads(case_lab_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as error:
        check.check(False, "case-lab-manifest-json", str(error))
        return
    check.check(
        case_lab_manifest.get("schema_version") == gallery["case_lab_schema_version"],
        "case-lab-manifest-schema",
    )
    check.check(case_lab_manifest.get("generator") == "image-2", "case-lab-generator")
    check.check(
        case_lab_manifest.get("status") == "READY_FOR_HUMAN_REVIEW",
        "case-lab-status",
    )
    case_assets = case_lab_manifest.get("assets")
    check.check(
        isinstance(case_assets, list) and len(case_assets) == gallery["case_lab_count"],
        "case-lab-manifest-count",
        f"found={len(case_assets) if isinstance(case_assets, list) else 'non-list'}",
    )
    if not isinstance(case_assets, list) or len(case_assets) != gallery["case_lab_count"]:
        return
    case_finals: list[str] = []
    case_webps: list[str] = []
    case_thumbnails: list[str] = []
    case_previews: list[str] = []
    for entry in case_assets:
        issues = case_lab_entry_shape_issues(entry)
        asset_id = entry.get("id", "<missing>") if isinstance(entry, dict) else "<non-object>"
        check.check(not issues, "case-lab-entry-shape", f"{asset_id}: {', '.join(issues)}")
        if issues:
            continue
        validate_case_lab_artifact(root, asset_id, "original", entry["original"], check)
        case_finals.append(validate_case_lab_artifact(root, asset_id, "final", entry["final"], check) or "")
        case_webps.append(validate_case_lab_artifact(root, asset_id, "public_webp", entry["public_webp"], check) or "")
        case_thumbnails.append(validate_case_lab_artifact(root, asset_id, "thumbnail", entry["thumbnail"], check) or "")
        case_previews.append(validate_case_lab_artifact(root, asset_id, "preview", entry["preview"], check) or "")
    check.check(len(set(case_finals)) == gallery["case_lab_count"], "case-lab-final-paths-unique")
    check.check(len(set(case_webps)) == gallery["case_lab_count"], "case-lab-webp-paths-unique")
    check.check(len(set(case_thumbnails)) == gallery["case_lab_count"], "case-lab-thumbnail-paths-unique")
    check.check(len(set(case_previews)) == gallery["case_lab_count"], "case-lab-preview-paths-unique")

    expected_primary_count = gallery["legacy_count"] + gallery["launch_count"] + gallery["case_lab_count"]
    check.check(
        len(expected_hashes) + len(launch_finals) + len(case_finals) == expected_primary_count,
        "gallery-primary-count",
        f"found={len(expected_hashes) + len(launch_finals) + len(case_finals)} expected={expected_primary_count}",
    )

    readme = root / "README.md"
    image_targets = [target.split("#", 1)[0].strip("<>") for target in IMAGE_LINK.findall(readme.read_text(encoding="utf-8"))]
    featured_targets = gallery["readme_featured_images"]
    check.check(image_targets[: len(featured_targets)] == featured_targets, "readme-featured-images")
    featured_files = [safe_relative_file(root, target) for target in featured_targets]
    featured_size = sum(path.stat().st_size for path in featured_files if path is not None)
    check.check(len(featured_files) == len(featured_targets) and all(featured_files), "readme-featured-images-present")
    check.check(
        featured_size < gallery["readme_featured_max_bytes"],
        "readme-featured-under-4mb",
        f"bytes={featured_size}",
    )


def validate_case_labels(root: Path, check: Validation) -> None:
    expected = {
        "real-productization.md": ("仓库产物案例一", "可打开核对的产物"),
        "prompt-workflows-productization.md": ("仓库产物案例二", "可打开核对的产物"),
        "gallery-qa-productization.md": ("仓库产物案例三", "可打开核对的产物"),
    }
    for filename, labels in expected.items():
        text = (root / "docs/cases" / filename).read_text(encoding="utf-8")
        for label in labels:
            check.check(label in text, "case-fact-label", f"{filename}: {label}")
    retired = ("knowledge-tutorial.md", "personal-experience.md", "workplace-tool.md", "public-run-placeholder.md")
    for filename in retired:
        check.check(not (root / "docs/cases" / filename).exists(), "retired-fictional-case-absent", filename)

    case_lab_markers = {
        "docs/gallery/case-lab/README.md": (
            "内页必须交付已经填写的教学对象",
            "对象：小红书图文创作者",
            "15 种风格、8 种布局、8 套配色、21 个预设",
            "决定：新增三套高密度视觉",
        ),
        "docs/gallery/case-lab/prompts/02-youth-worksheet.md": (
            "对象：小红书图文创作者",
            "动作：先定义可保存对象",
            "完成：七页图文创作包",
        ),
        "docs/gallery/case-lab/prompts/04-editorial-workflow.md": (
            "输入：15 风格 · 8 布局 · 8 配色",
            "判断：按读者任务选 21 预设",
            "规格 → 方法 → 案例 → README → 验证 → 交接",
        ),
        "docs/gallery/case-lab/prompts/06-data-decision-card.md": (
            "决定：新增三套高密度视觉",
            "依据：现有首发偏黄纸与低密度",
            "下一步：案例暂存 → 移动端 QA → 再升级",
        ),
    }
    for relative, markers in case_lab_markers.items():
        body = (root / relative).read_text(encoding="utf-8")
        for marker in markers:
            check.check(marker in body, "case-lab-filled-term", f"{relative}: {marker}")


def unverified_platform_claim_lines(text: str) -> list[str]:
    claim_lines = []
    for line in text.splitlines():
        if not re.search(r"(?:Codex|Claude(?: Code)?|WorkBuddy)", line):
            continue
        if not re.search(r"(?:已支持|已实测支持|正式支持|连续两轮通过)", line):
            continue
        if re.search(r"(?:不写|不可写|并非|不是|尚未|未完成|不等于|不能|不得|仍不)", line):
            continue
        claim_lines.append(line.strip())
    return claim_lines


def validate_install_paths(root: Path, contract: dict, check: Validation) -> None:
    text = (root / "README.md").read_text(encoding="utf-8")
    for install_path in contract["required_install_paths"]:
        check.check(install_path in text, "exact-install-path", install_path)
    status_language = "仍不写“已支持”" in text or "不写任何平台“已支持”" in text
    check.check(status_language, "unverified-platform-status-language")
    claim_lines = unverified_platform_claim_lines(text)
    check.check(not claim_lines, "no-unverified-platform-claim", " | ".join(claim_lines))


def unsafe_authentic_example_phrases(relative: str, body: str) -> list[str]:
    return [marker for marker in AUTHENTIC_EXAMPLE_FORBIDDEN.get(relative, ()) if marker in body]


def authentic_example_issues(root: Path) -> list[str]:
    issues: list[str] = []
    for relative, required_markers in AUTHENTIC_EXAMPLE_REQUIRED.items():
        body = (root / relative).read_text(encoding="utf-8")
        markers = required_markers if isinstance(required_markers, tuple) else (required_markers,)
        for marker in markers:
            if marker not in body:
                issues.append(f"missing:{relative}:{marker}")
    for relative in AUTHENTIC_EXAMPLE_FORBIDDEN:
        body = (root / relative).read_text(encoding="utf-8")
        for marker in unsafe_authentic_example_phrases(relative, body):
            issues.append(f"forbidden:{relative}:{marker}")
    return issues


def validate_authentic_examples(root: Path, check: Validation) -> None:
    issues = authentic_example_issues(root)
    check.check(not issues, "authentic-example-contract", "; ".join(issues))


def sensitive_text_issues(label: str, text: str) -> list[str]:
    return [f"{label}: {pattern.pattern}" for pattern in FORBIDDEN_TEXT if pattern.search(text)]


def validate_scrubbed_tree(root: Path, contract: dict, check: Validation) -> None:
    for relative in contract["public_text_roots"]:
        path = root / relative
        paths = [path] if path.is_file() else regular_files(path)
        for item in paths:
            if item.suffix.lower() in TEXT_SUFFIXES:
                for issue in sensitive_text_issues(str(item.relative_to(root)), item.read_text(encoding="utf-8")):
                    check.check(False, "public-tree-scrub", issue)
    check.check(True, "public-tree-scrub", "no forbidden private traces")


def validate_release_sources(root: Path, contract: dict, check: Validation) -> None:
    for archive_spec in contract["archives"].values():
        source = root / archive_spec["source"]
        links = symlinks_in(source)
        check.check(
            not links,
            "release-source-no-symlink",
            archive_spec["source"] if not links else str(links[0].relative_to(root)),
        )
        license_path = root / archive_spec["license"]
        check.check(
            license_path.is_file()
            and not license_path.is_symlink()
            and license_path.read_text(encoding="utf-8").startswith("MIT License"),
            "release-license-source",
            archive_spec["source"],
        )


def archive_members(
    source: Path, archive_root: str, license_source: Path | None = None
) -> list[tuple[Path, str]]:
    members = [
        (path, f"{archive_root}/{path.relative_to(source).as_posix()}")
        for path in regular_files(source)
    ]
    if license_source is not None:
        if license_source.is_symlink() or not license_source.is_file():
            raise ValueError("release license source is unsafe")
        members.append((license_source, f"{archive_root}/LICENSE"))
    return sorted(members, key=lambda item: item[1])


def build_archive(
    source: Path,
    destination: Path,
    archive_root: str,
    license_source: Path | None = None,
) -> None:
    links = symlinks_in(source)
    if links:
        raise ValueError(f"release source contains symlink: {links[0]}")
    destination.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(destination, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for source_file, archive_name in archive_members(source, archive_root, license_source):
            member = zipfile.ZipInfo(archive_name)
            member.date_time = (1980, 1, 1, 0, 0, 0)
            member.create_system = 3
            member.external_attr = 0o100644 << 16
            member.compress_type = zipfile.ZIP_DEFLATED
            archive.writestr(member, source_file.read_bytes(), compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)


def validate_archive(
    archive_path: Path,
    source: Path,
    archive_root: str,
    check: Validation,
    license_source: Path | None = None,
) -> None:
    with zipfile.ZipFile(archive_path) as archive:
        infos = archive.infolist()
        names = [info.filename for info in infos]
        expected_names = [name for _, name in archive_members(source, archive_root, license_source)]
        check.check(names == expected_names, "release-allowlist", archive_path.name)
        check.check(all(name.startswith(f"{archive_root}/") for name in names), "release-single-root", archive_path.name)
        if license_source is not None:
            license_member = f"{archive_root}/LICENSE"
            check.check(license_member in names, "release-license-present", archive_path.name)
            check.check(
                license_member in names and archive.read(license_member) == license_source.read_bytes(),
                "release-license-identical",
                archive_path.name,
            )
        for info in infos:
            path_parts = set(Path(info.filename).parts)
            private_member = any(
                token in part.lower()
                for part in path_parts
                for token in FORBIDDEN_PATH_PARTS
            )
            check.check(not private_member, "release-no-private-path", info.filename)
            if Path(info.filename).suffix.lower() in TEXT_SUFFIXES:
                text = archive.read(info).decode("utf-8")
                for issue in sensitive_text_issues(f"{archive_path.name}:{info.filename}", text):
                    check.check(False, "release-snapshot-scrub", issue)


def build_release(root: Path, output: Path, contract: dict, check: Validation) -> None:
    output.mkdir(parents=True, exist_ok=True)
    digests: list[tuple[str, str]] = []
    for filename, archive_spec in sorted(contract["archives"].items()):
        source = root / archive_spec["source"]
        license_source = root / archive_spec["license"]
        destination = output / filename
        build_archive(source, destination, archive_spec["root"], license_source)
        validate_archive(destination, source, archive_spec["root"], check, license_source)
        digests.append((sha256(destination), filename))
    sums = "".join(f"{digest}  {filename}\n" for digest, filename in digests)
    (output / "SHA256SUMS").write_text(sums, encoding="utf-8")
    check.check((output / "SHA256SUMS").read_text(encoding="utf-8") == sums, "sha256sums-written")


def reproducibility_check(root: Path, contract: dict, output: Path, check: Validation) -> None:
    with tempfile.TemporaryDirectory(prefix="xhs-release-rebuild-") as temporary:
        second = Path(temporary)
        second_check = Validation()
        build_release(root, second, contract, second_check)
        for filename in contract["archives"]:
            check.check(
                (output / filename).read_bytes() == (second / filename).read_bytes(),
                "repeatable-zip-bytes",
                filename,
            )
        check.check(
            (output / "SHA256SUMS").read_bytes() == (second / "SHA256SUMS").read_bytes(),
            "repeatable-sha256sums-bytes",
        )


def negative_tests(check: Validation) -> None:
    private_path_fixture = "path=/" + "Users/example/private"
    check.check(bool(sensitive_text_issues("fixture", private_path_fixture)), "negative-private-path-detected")
    credential_fixture = "api" + "_key=not-a-secret"
    check.check(bool(sensitive_text_issues("fixture", credential_fixture)), "negative-credential-pattern-detected")
    with tempfile.TemporaryDirectory(prefix="xhs-release-negative-") as temporary:
        root = Path(temporary) / "skill"
        root.mkdir()
        (root / "SKILL.md").write_text("---\nname: skill\ndescription: x\n---\n", encoding="utf-8")
        archive = Path(temporary) / "bad.zip"
        with zipfile.ZipFile(archive, "w") as bad:
            bad.writestr("skill/raw-output.md", "private")
        with zipfile.ZipFile(archive) as bad:
            check.check(
                any(
                    any(token in part.lower() for part in Path(item.filename).parts for token in FORBIDDEN_PATH_PARTS)
                    for item in bad.infolist()
                ),
                "negative-private-member-detected",
            )
        one = Path(temporary) / "one.zip"
        two = Path(temporary) / "two.zip"
        build_archive(root, one, "skill")
        build_archive(root, two, "skill")
        check.check(one.read_bytes() == two.read_bytes(), "negative-test-deterministic-builder")
        symlink = root / "linked.md"
        symlink.symlink_to(root / "SKILL.md")
        check.check(bool(symlinks_in(root)), "negative-release-source-symlink-detected")
        try:
            build_archive(root, Path(temporary) / "symlink.zip", "skill")
        except ValueError:
            check.check(True, "negative-release-build-symlink-rejected")
        else:
            check.check(False, "negative-release-build-symlink-rejected")
    check.check(
        not valid_preset_axes("不存在风格 × 路线 × 钴蓝留白", {"工程蓝图"}, {"路线"}, {"钴蓝留白"}),
        "negative-preset-style-membership-detected",
    )
    check.check(
        bool(launch_entry_shape_issues({"id": "missing-artifacts", "final": {}})),
        "negative-launch-manifest-shape-detected",
    )
    check.check(
        bool(case_lab_entry_shape_issues({"id": "missing-artifacts", "final": {}})),
        "negative-case-lab-manifest-shape-detected",
    )
    check.check(
        bool(
            unsafe_authentic_example_phrases(
                "xiaohongshu-carousel-cn/references/output-template.md",
                "- 可保存对象：一张已经填写、可复用的表。",
            )
        ),
        "negative-unconditional-filled-object-detected",
    )
    check.check(
        bool(unverified_platform_claim_lines("| Codex | 已支持 |")),
        "negative-unverified-platform-claim-detected",
    )
    check.check(
        not unverified_platform_claim_lines("Codex 已完成单次 smoke；不可写“已支持”。"),
        "negative-unverified-platform-negation-allowed",
    )


def validate_source(root: Path, contract: dict, check: Validation) -> None:
    check.check(contract.get("release_version") == VERSION, "release-version", VERSION)
    validate_frontmatter(root, check)
    validate_skill_creator(root, check)
    validate_preset_router(root, check)
    validate_markdown(root, check)
    validate_images(root, contract, check)
    validate_case_labels(root, check)
    validate_install_paths(root, contract, check)
    validate_authentic_examples(root, check)
    validate_scrubbed_tree(root, contract, check)
    validate_release_sources(root, contract, check)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--output", type=Path)
    parser.add_argument("--build", action="store_true")
    parser.add_argument("--reproducibility", action="store_true")
    parser.add_argument("--negative-tests", action="store_true")
    args = parser.parse_args()
    root = args.root.resolve()
    check = Validation()
    contract = load_contract(root)
    validate_source(root, contract, check)
    if args.negative_tests:
        negative_tests(check)
    if args.build:
        if args.output is None:
            parser.error("--build requires --output")
        build_release(root, args.output.resolve(), contract, check)
        if args.reproducibility:
            reproducibility_check(root, contract, args.output.resolve(), check)
    check.require()


if __name__ == "__main__":
    main()
