"""Tests for RulesEngine and extension mapping."""

from pathlib import Path

import pytest

from app.rules import DEFAULT_EXTENSION_MAP, RulesEngine


@pytest.mark.parametrize(
    "name,category",
    [
        ("photo.jpg", "Images"),
        ("clip.mp4", "Videos"),
        ("song.mp3", "Audio"),
        ("readme.txt", "Documents"),
        ("sheet.xlsx", "Spreadsheets"),
        ("slides.pptx", "Presentations"),
        ("bundle.zip", "Archives"),
        ("main.py", "Code"),
        ("setup.exe", "Installers"),
        ("doc.pdf", "PDFs"),
        ("unknown.xyz", "Others"),
    ],
)
def test_default_categories(name: str, category: str) -> None:
    engine = RulesEngine()
    assert engine.category_for_path(Path(name)) == category


def test_custom_rule_overrides_default() -> None:
    engine = RulesEngine(custom_rules={".py": "Scripts"})
    assert engine.category_for_path(Path("app.py")) == "Scripts"


def test_custom_rule_new_extension() -> None:
    engine = RulesEngine(custom_rules={".psd": "Design"})
    assert engine.category_for_path(Path("ui.psd")) == "Design"


def test_custom_rule_normalized_without_dot() -> None:
    engine = RulesEngine(custom_rules={"blend": "3D"})
    assert engine.category_for_path(Path("scene.blend")) == "3D"


def test_default_map_coverage_sample() -> None:
    assert DEFAULT_EXTENSION_MAP[".png"] == "Images"
