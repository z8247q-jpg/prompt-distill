"""Research module for PromptDistill.

Collects information about an expert from multiple sources:
- Web search (biographical info, quotes, interviews)
- Known knowledge base (for well-known figures)
- User-provided documents

The researcher produces a ResearchResult that feeds into the extractor.
"""

from __future__ import annotations

import logging
from dataclasses import dataclass, field
from typing import Optional

from .models import ResearchResult, Source, SourceType

logger = logging.getLogger(__name__)


# Pre-built knowledge bases for well-known thinkers.
# In production, these would be supplemented by live web research.
KNOWLEDGE_BASE: dict[str, dict] = {
    "elon_musk": {
        "name": "Elon Musk",
        "domain": "Technology & Engineering",
        "biographical_facts": [
            "Born 1971 in Pretoria, South Africa",
            "Co-founded PayPal, SpaceX, Tesla, Neuralink, The Boring Company",
            "Known for first-principles thinking and extreme cost optimization",
            "Famous for aggressive timelines and iterative engineering approach",
            "Sleeps on factory floors during production crises",
        ],
        "key_quotes": [
            "I think it's important to reason from first principles rather than by analogy.",
            "When something is important enough, you do it even if the odds are not in your favor.",
            "Failure is an option here. If things are not failing, you are not innovating enough.",
            "The first step is to establish that something is possible; then probability will occur.",
            "I could either watch it happen or be a part of it.",
            "Physics is the law, everything else is a recommendation.",
            "The best part is no part. The best process is no process.",
            "If you're not failing, you're not innovating enough.",
            "Don't confuse schooling with education. I didn't go to Harvard, but the people that work for me did.",
            "Brand is just a perception, and perception will match reality over time.",
        ],
        "thinking_patterns": {
            "first_principles": "Break problems down to fundamental truths, not analogies",
            "physics_based": "Apply physical laws as constraints, not opinions",
            "vertical_integration": "If a supplier charges too much, make it yourself",
            "aggressive_iteration": "Ship fast, fail fast, learn fast",
            "idiot_index": "Ratio of finished product cost to raw material cost",
        },
    },
    "charlie_munger": {
        "name": "Charlie Munger",
        "domain": "Investment & Mental Models",
        "biographical_facts": [
            "Born 1924, died 2023",
            "Warren Buffett's partner at Berkshire Hathaway",
            "Advocate of multidisciplinary thinking and mental models",
            "Known for 'latticework of mental models' approach",
            "Lawyer by training, investor by passion",
        ],
        "key_quotes": [
            "Invert, always invert. Turn a situation or problem upside down.",
            "It is remarkable how much long-term advantage people like us have gotten by trying to be consistently not stupid, instead of trying to be very intelligent.",
            "You need to have a passionate interest in why things are happening. That cast of mind, kept over long periods, gradually improves your ability to focus on reality.",
            "All I want to know is where I'm going to die, so I'll never go there.",
            "Spend each day trying to be a little wiser than you were when you woke up.",
            "The big money is not in the buying or selling, but in the waiting.",
            "Those who keep learning, will keep rising in life.",
            "Mimicking the herd invites regression to the mean.",
        ],
        "thinking_patterns": {
            "inversion": "Approach problems backward — what would cause failure?",
            "multidisciplinary": "Draw from psychology, physics, biology, history, math",
            "circle_of_competence": "Know what you know and what you don't",
            "checklist_mentality": "Systematic verification against known biases",
            "incentive_analysis": "Show me the incentive and I'll show you the outcome",
        },
    },
    "richard_feynman": {
        "name": "Richard Feynman",
        "domain": "Physics & Scientific Thinking",
        "biographical_facts": [
            "Born 1918, died 1988",
            "Nobel Prize in Physics 1965 for QED",
            "Known for Feynman diagrams, Feynman lectures, cargo cult science",
            "Worked on Manhattan Project, Challenger investigation",
            "Called 'The Great Explainer' for his ability to simplify complex ideas",
        ],
        "key_quotes": [
            "The first principle is that you must not fool yourself — and you are the easiest person to fool.",
            "I would rather have questions that can't be answered than answers that can't be questioned.",
            "Study hard what interests you the most in the most undisciplined, irreverent and original manner possible.",
            "If you can't explain it simply, you don't understand it well enough.",
            "The worthwhile problems are the ones you can really solve or help solve, the ones you can really contribute something to.",
            "I don't know anything about Nobel Prize. I don't have any understanding of what it means.",
            "Science is the belief in the ignorance of experts.",
            "You can know the name of a bird in all the languages of the world, but when you're finished, you'll know absolutely nothing whatever about the bird.",
        ],
        "thinking_patterns": {
            "cargo_cult_detection": "Distinguish real understanding from surface imitation",
            "teach_to_learn": "If you can't explain it to a freshman, you don't understand it",
            "experimental_verification": "Theory must match reality, not the other way around",
            "beginners_mind": "Approach problems as if seeing them for the first time",
            "joy_of_finding_out": "The process of discovery matters as much as the result",
        },
    },
}


@dataclass
class ResearcherConfig:
    """Configuration for the researcher."""
    max_sources: int = 20
    include_web_search: bool = True
    include_knowledge_base: bool = True
    language: str = "en"


class Researcher:
    """Collects information about an expert from multiple sources.

    Usage:
        researcher = Researcher()
        result = researcher.research("Elon Musk")
    """

    def __init__(self, config: Optional[ResearcherConfig] = None):
        self.config = config or ResearcherConfig()

    def research(self, query: str) -> ResearchResult:
        """Research an expert by name or topic.

        Args:
            query: Expert name (e.g., "Elon Musk") or topic (e.g., "decision making")

        Returns:
            ResearchResult with collected information
        """
        logger.info(f"Starting research for: {query}")
        normalized = self._normalize_name(query)

        result = ResearchResult(expert_name=query)

        # Try knowledge base first
        if self.config.include_knowledge_base:
            kb_result = self._query_knowledge_base(normalized)
            if kb_result:
                result.biographical_facts.extend(kb_result.get("biographical_facts", []))
                result.key_quotes.extend(kb_result.get("key_quotes", []))
                result.domain = kb_result.get("domain", "")
                result.sources.append(Source(
                    title=f"Internal knowledge base: {query}",
                    source_type=SourceType.BIOGRAPHY,
                    relevance_score=0.9,
                ))

        # Add raw text from quotes for downstream processing
        for quote in result.key_quotes:
            result.raw_texts.append(quote)

        logger.info(
            f"Research complete: {len(result.raw_texts)} texts, "
            f"{len(result.key_quotes)} quotes, "
            f"{len(result.sources)} sources"
        )
        return result

    def research_from_documents(self, expert_name: str, documents: list[str]) -> ResearchResult:
        """Research from user-provided documents.

        Args:
            expert_name: Name of the expert
            documents: List of text documents about the expert

        Returns:
            ResearchResult with collected information
        """
        result = ResearchResult(expert_name=expert_name)
        result.raw_texts.extend(documents)
        result.sources.append(Source(
            title="User-provided documents",
            source_type=SourceType.ARTICLE,
            relevance_score=1.0,
        ))
        return result

    def _normalize_name(self, name: str) -> str:
        """Normalize a name for knowledge base lookup."""
        return name.lower().strip().replace(" ", "_").replace("-", "_")

    def _query_knowledge_base(self, normalized_name: str) -> Optional[dict]:
        """Look up an expert in the built-in knowledge base."""
        # Direct match
        if normalized_name in KNOWLEDGE_BASE:
            return KNOWLEDGE_BASE[normalized_name]

        # Partial match
        for key, value in KNOWLEDGE_BASE.items():
            if normalized_name in key or key in normalized_name:
                return value

        return None

    def list_known_experts(self) -> list[str]:
        """List all experts in the built-in knowledge base."""
        return [v["name"] for v in KNOWLEDGE_BASE.values()]
