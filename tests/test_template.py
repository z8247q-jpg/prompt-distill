"""Tests for the template engine."""

import pytest
from pathlib import Path
import tempfile

from prompt_distill.distiller import Distiller
from prompt_distill.extractor import Extractor
from prompt_distill.researcher import Researcher
from prompt_distill.template import TemplateEngine


@pytest.fixture
def elon_framework():
    """Create a framework for template testing."""
    researcher = Researcher()
    extractor = Extractor()
    distiller = Distiller()

    research = researcher.research("Elon Musk")
    extraction = extractor.extract(research)
    return distiller.distill(research, extraction)


class TestTemplateEngine:
    """Tests for TemplateEngine."""

    def test_render_produces_string(self, elon_framework):
        engine = TemplateEngine()
        result = engine.render(elon_framework)
        assert isinstance(result, str)
        assert len(result) > 100

    def test_render_contains_expert_name(self, elon_framework):
        engine = TemplateEngine()
        result = engine.render(elon_framework)
        assert "Elon Musk" in result

    def test_render_contains_mental_models(self, elon_framework):
        engine = TemplateEngine()
        result = engine.render(elon_framework)
        assert "Mental Models" in result
        assert "First Principles" in result

    def test_render_contains_heuristics(self, elon_framework):
        engine = TemplateEngine()
        result = engine.render(elon_framework)
        assert "Heuristics" in result

    def test_render_contains_expression_dna(self, elon_framework):
        engine = TemplateEngine()
        result = engine.render(elon_framework)
        assert "Expression DNA" in result
        assert "Tone" in result

    def test_render_contains_triggers(self, elon_framework):
        engine = TemplateEngine()
        result = engine.render(elon_framework)
        assert "When to Use" in result

    def test_render_contains_limitations(self, elon_framework):
        engine = TemplateEngine()
        result = engine.render(elon_framework)
        assert "When NOT to Use" in result

    def test_render_to_file(self, elon_framework):
        engine = TemplateEngine()
        with tempfile.TemporaryDirectory() as tmpdir:
            output_path = Path(tmpdir) / "test_output.md"
            result = engine.render_to_file(elon_framework, output_path)
            assert result.exists()
            content = result.read_text(encoding="utf-8")
            assert "Elon Musk" in content

    def test_render_all_experts(self):
        """Test rendering works for all built-in experts."""
        engine = TemplateEngine()
        for name in ["Elon Musk", "Charlie Munger", "Richard Feynman"]:
            researcher = Researcher()
            extractor = Extractor()
            distiller = Distiller()

            research = researcher.research(name)
            extraction = extractor.extract(research)
            framework = distiller.distill(research, extraction)

            result = engine.render(framework)
            assert name in result
            assert len(result) > 500
