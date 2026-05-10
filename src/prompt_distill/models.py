"""Data models for PromptDistill.

Defines the core structures for mental models, heuristics, expression DNA,
and complete distilled thinking frameworks.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Optional


class SourceType(Enum):
    """Types of information sources."""
    BOOK = "book"
    INTERVIEW = "interview"
    SPEECH = "speech"
    TWEET = "tweet"
    ARTICLE = "article"
    PODCAST = "podcast"
    TESTIMONY = "testimony"
    BIOGRAPHY = "biography"
    LETTER = "letter"


@dataclass
class Source:
    """A reference to an information source."""
    title: str
    source_type: SourceType
    url: Optional[str] = None
    date: Optional[str] = None
    relevance_score: float = 0.0


@dataclass
class MentalModel:
    """A core mental model — a lens for understanding the world."""
    name: str
    description: str
    origin: str  # Where this model comes from
    application: str  # How to apply it
    example: str  # Concrete example from the expert
    tags: list[str] = field(default_factory=list)


@dataclass
class Heuristic:
    """A decision heuristic — a rule of thumb for action."""
    name: str
    rule: str  # The actual rule, stated concisely
    context: str  # When this applies
    anti_pattern: str  # What NOT to do
    example: str  # Real example
    priority: int = 0  # Lower = more fundamental


@dataclass
class ExpressionDNA:
    """The linguistic and stylistic fingerprint of a thinker."""
    tone: str  # Overall tone (e.g., "blunt, irreverent, technical")
    vocabulary: list[str]  # Signature words/phrases
    sentence_patterns: list[str]  # Common sentence structures
    thinking_rhythm: str  # How they pace their reasoning (short bursts vs flowing)
    metaphors: list[str]  # Recurring metaphor domains
    humor_style: str  # Type of humor, if any
    rhetorical_devices: list[str]  # Common persuasive techniques
    anti_patterns: list[str]  # Things they NEVER do in expression


@dataclass
class TriggerCondition:
    """When to activate this thinking framework."""
    keywords: list[str]  # Trigger keywords
    scenarios: list[str]  # Scenario descriptions
    question_types: list[str]  # Types of questions this handles well


@dataclass
class Limitation:
    """Where this thinking framework should NOT be applied."""
    scenario: str
    reason: str
    alternative: Optional[str] = None


@dataclass
class ThinkingFramework:
    """A complete distilled thinking framework for one expert."""
    expert_name: str
    tagline: str  # One-line description
    domain: str  # Primary domain of expertise
    mental_models: list[MentalModel]  # 5 core mental models
    heuristics: list[Heuristic]  # 8 decision heuristics
    expression_dna: ExpressionDNA
    triggers: TriggerCondition
    limitations: list[Limitation]
    sources: list[Source] = field(default_factory=list)
    version: str = "1.0"

    def validate(self) -> list[str]:
        """Validate the framework meets requirements."""
        errors = []
        if len(self.mental_models) < 5:
            errors.append(f"Need at least 5 mental models, got {len(self.mental_models)}")
        if len(self.heuristics) < 8:
            errors.append(f"Need at least 8 heuristics, got {len(self.heuristics)}")
        if not self.expression_dna.vocabulary:
            errors.append("Expression DNA must have vocabulary entries")
        return errors


@dataclass
class ResearchResult:
    """Raw research results about an expert."""
    expert_name: str
    raw_texts: list[str] = field(default_factory=list)
    sources: list[Source] = field(default_factory=list)
    key_quotes: list[str] = field(default_factory=list)
    biographical_facts: list[str] = field(default_factory=list)
    domain: str = ""


@dataclass
class ExtractionResult:
    """Structured extraction from raw research."""
    mental_models: list[MentalModel] = field(default_factory=list)
    heuristics: list[Heuristic] = field(default_factory=list)
    expression_patterns: dict = field(default_factory=dict)
    raw_insights: list[str] = field(default_factory=list)
