"""Tests for the researcher module."""

import pytest

from prompt_distill.models import SourceType
from prompt_distill.researcher import Researcher, ResearcherConfig


class TestResearcher:
    """Tests for Researcher."""

    def test_research_known_expert(self):
        researcher = Researcher()
        result = researcher.research("Elon Musk")
        assert result.expert_name == "Elon Musk"
        assert len(result.key_quotes) > 0
        assert len(result.biographical_facts) > 0
        assert result.domain != ""

    def test_research_unknown_expert(self):
        researcher = Researcher()
        result = researcher.research("Unknown Person XYZ")
        assert result.expert_name == "Unknown Person XYZ"
        # Should still return a valid result, just with less data

    def test_list_known_experts(self):
        researcher = Researcher()
        experts = researcher.list_known_experts()
        assert len(experts) >= 3
        assert any("Musk" in e for e in experts)
        assert any("Munger" in e for e in experts)
        assert any("Feynman" in e for e in experts)

    def test_research_from_documents(self):
        researcher = Researcher()
        docs = ["Document 1 content", "Document 2 content"]
        result = researcher.research_from_documents("Test Expert", docs)
        assert len(result.raw_texts) == 2
        assert len(result.sources) == 1
        assert result.sources[0].source_type == SourceType.ARTICLE

    def test_config_max_sources(self):
        config = ResearcherConfig(max_sources=5)
        researcher = Researcher(config)
        assert researcher.config.max_sources == 5

    def test_case_insensitive_lookup(self):
        researcher = Researcher()
        result1 = researcher.research("elon musk")
        result2 = researcher.research("ELON MUSK")
        assert len(result1.key_quotes) == len(result2.key_quotes)
