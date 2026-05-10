"""Tests for data models."""

import pytest

from prompt_distill.models import (
    ExpressionDNA,
    Heuristic,
    Limitation,
    MentalModel,
    Source,
    SourceType,
    ThinkingFramework,
    TriggerCondition,
)


def _make_framework(
    n_models: int = 5,
    n_heuristics: int = 8,
) -> ThinkingFramework:
    """Helper to create a test framework."""
    models = [
        MentalModel(
            name=f"Model {i}",
            description=f"Description {i}",
            origin="test",
            application="test",
            example="test",
        )
        for i in range(n_models)
    ]
    heuristics = [
        Heuristic(
            name=f"Heuristic {i}",
            rule=f"Rule {i}",
            context="test",
            anti_pattern="test",
            example="test",
        )
        for i in range(n_heuristics)
    ]
    return ThinkingFramework(
        expert_name="Test Expert",
        tagline="Test tagline",
        domain="Testing",
        mental_models=models,
        heuristics=heuristics,
        expression_dna=ExpressionDNA(
            tone="neutral",
            vocabulary=["test"],
            sentence_patterns=["test pattern"],
            thinking_rhythm="moderate",
            metaphors=["test"],
            humor_style="none",
            rhetorical_devices=["test"],
            anti_patterns=["test"],
        ),
        triggers=TriggerCondition(
            keywords=["test"],
            scenarios=["test scenario"],
            question_types=["test question"],
        ),
        limitations=[
            Limitation(scenario="test", reason="test"),
        ],
    )


class TestThinkingFramework:
    """Tests for ThinkingFramework validation."""

    def test_valid_framework(self):
        framework = _make_framework()
        errors = framework.validate()
        assert errors == []

    def test_too_few_mental_models(self):
        framework = _make_framework(n_models=3)
        errors = framework.validate()
        assert any("mental models" in e for e in errors)

    def test_too_few_heuristics(self):
        framework = _make_framework(n_heuristics=5)
        errors = framework.validate()
        assert any("heuristics" in e for e in errors)

    def test_empty_vocabulary(self):
        framework = _make_framework()
        framework.expression_dna.vocabulary = []
        errors = framework.validate()
        assert any("vocabulary" in e for e in errors)


class TestMentalModel:
    """Tests for MentalModel."""

    def test_creation(self):
        model = MentalModel(
            name="Test",
            description="A test model",
            origin="test",
            application="test",
            example="test",
            tags=["a", "b"],
        )
        assert model.name == "Test"
        assert len(model.tags) == 2


class TestSource:
    """Tests for Source."""

    def test_source_types(self):
        for st in SourceType:
            source = Source(title="test", source_type=st)
            assert source.source_type == st


class TestHeuristic:
    """Tests for Heuristic."""

    def test_priority_default(self):
        h = Heuristic(
            name="test",
            rule="test",
            context="test",
            anti_pattern="test",
            example="test",
        )
        assert h.priority == 0
