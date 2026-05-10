"""Tests for the extractor module."""

import pytest

from prompt_distill.extractor import Extractor
from prompt_distill.models import ResearchResult


@pytest.fixture
def sample_research() -> ResearchResult:
    """Create a sample research result for testing."""
    return ResearchResult(
        expert_name="Elon Musk",
        domain="Technology & Engineering",
        raw_texts=[
            "I think it's important to reason from first principles rather than by analogy.",
            "The first step is to establish that something is possible; then probability will occur.",
            "When something is important enough, you do it even if the odds are not in your favor.",
        ],
        key_quotes=[
            "The best part is no part. The best process is no process. Eliminate before optimizing.",
            "Failure is an option here. If things are not failing, you are not innovating enough.",
            "Physics is the law, everything else is a recommendation. Always check the physics first.",
        ],
        biographical_facts=[
            "Born 1971 in Pretoria, South Africa",
            "Co-founded PayPal, SpaceX, Tesla",
        ],
    )


class TestExtractor:
    """Tests for Extractor."""

    def test_extract_returns_result(self, sample_research):
        extractor = Extractor()
        result = extractor.extract(sample_research)
        assert result is not None

    def test_extract_finds_mental_models(self, sample_research):
        extractor = Extractor()
        result = extractor.extract(sample_research)
        assert len(result.mental_models) > 0

    def test_extract_finds_heuristics(self, sample_research):
        extractor = Extractor()
        result = extractor.extract(sample_research)
        assert len(result.heuristics) > 0

    def test_extract_analyzes_expression(self, sample_research):
        extractor = Extractor()
        result = extractor.extract(sample_research)
        assert "tone" in result.expression_patterns
        assert "vocabulary" in result.expression_patterns

    def test_extract_with_empty_research(self):
        extractor = Extractor()
        empty_research = ResearchResult(expert_name="Nobody")
        result = extractor.extract(empty_research)
        # Should not crash, just return empty/minimal results
        assert result is not None
