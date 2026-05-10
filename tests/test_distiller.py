"""Tests for the distiller module."""

import pytest

from prompt_distill.distiller import Distiller
from prompt_distill.extractor import Extractor
from prompt_distill.models import ResearchResult
from prompt_distill.researcher import Researcher


@pytest.fixture
def elon_framework():
    """Create a complete framework for Elon Musk."""
    researcher = Researcher()
    extractor = Extractor()
    distiller = Distiller()

    research = researcher.research("Elon Musk")
    extraction = extractor.extract(research)
    return distiller.distill(research, extraction)


class TestDistiller:
    """Tests for Distiller."""

    def test_distill_produces_framework(self, elon_framework):
        assert elon_framework is not None
        assert elon_framework.expert_name == "Elon Musk"

    def test_distill_has_five_mental_models(self, elon_framework):
        assert len(elon_framework.mental_models) == 5

    def test_distill_has_eight_heuristics(self, elon_framework):
        assert len(elon_framework.heuristics) == 8

    def test_distill_has_expression_dna(self, elon_framework):
        assert elon_framework.expression_dna.tone != ""
        assert len(elon_framework.expression_dna.vocabulary) > 0

    def test_distill_has_triggers(self, elon_framework):
        assert len(elon_framework.triggers.keywords) > 0
        assert len(elon_framework.triggers.scenarios) > 0

    def test_distill_has_limitations(self, elon_framework):
        assert len(elon_framework.limitations) > 0

    def test_distill_framework_validates(self, elon_framework):
        errors = elon_framework.validate()
        assert errors == [], f"Validation errors: {errors}"

    def test_distill_munger(self):
        researcher = Researcher()
        extractor = Extractor()
        distiller = Distiller()

        research = researcher.research("Charlie Munger")
        extraction = extractor.extract(research)
        framework = distiller.distill(research, extraction)

        assert framework.expert_name == "Charlie Munger"
        assert len(framework.mental_models) == 5
        assert len(framework.heuristics) == 8

    def test_distill_feynman(self):
        researcher = Researcher()
        extractor = Extractor()
        distiller = Distiller()

        research = researcher.research("Richard Feynman")
        extraction = extractor.extract(research)
        framework = distiller.distill(research, extraction)

        assert framework.expert_name == "Richard Feynman"
        assert len(framework.mental_models) == 5
        assert len(framework.heuristics) == 8
