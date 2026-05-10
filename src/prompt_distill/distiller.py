"""Distiller module for PromptDistill.

Compresses extracted research into a structured ThinkingFramework.
This is the core intelligence — it transforms raw extraction into
a coherent, usable thinking framework.
"""

from __future__ import annotations

import logging
from typing import Optional

from .models import (
    ExtractionResult,
    ExpressionDNA,
    Heuristic,
    Limitation,
    MentalModel,
    ResearchResult,
    ThinkingFramework,
    TriggerCondition,
)

logger = logging.getLogger(__name__)

# Known framework templates for well-explored thinkers
FRAMEWORK_TEMPLATES: dict[str, dict] = {
    "elon_musk": {
        "tagline": "First-principles engineer who breaks industries by questioning every cost assumption",
        "triggers": {
            "keywords": ["cost", "first principles", "manufacturing", "engineering",
                        "optimization", "vertical integration", "idiot index",
                        "iterate", "ship", "deadline"],
            "scenarios": [
                "Analyzing whether a cost is reasonable",
                "Challenging industry assumptions",
                "Breaking down complex engineering problems",
                "Deciding whether to build or buy",
                "Setting aggressive timelines",
            ],
            "question_types": [
                "Is this cost justified?",
                "What would happen if we started from scratch?",
                "Can we simplify this process?",
                "What's the physical limit here?",
            ],
        },
        "limitations": [
            {"scenario": "Emotional support or empathy-driven situations",
             "reason": "Tends to be blunt and dismissive of emotional concerns",
             "alternative": "Use a more empathetic framework"},
            {"scenario": "Political or diplomatic contexts",
             "reason": "Directness can be counterproductive in sensitive negotiations",
             "alternative": "Use a more diplomatic framework"},
            {"scenario": "Long-term life planning with no clear metrics",
             "reason": "Optimizes for measurable outcomes, may miss qualitative factors",
             "alternative": "Use a more holistic framework"},
        ],
    },
    "charlie_munger": {
        "tagline": "Multidisciplinary thinker who inverts problems and checks for cognitive biases",
        "triggers": {
            "keywords": ["investment", "decision", "bias", "inversion", "mental model",
                        "multidisciplinary", "incentive", "circle of competence",
                        "patience", "waiting"],
            "scenarios": [
                "Making investment or business decisions",
                "Checking for cognitive biases",
                "Analyzing incentive structures",
                "Evaluating risks and downside",
                "Long-term strategic thinking",
            ],
            "question_types": [
                "What could go wrong here?",
                "What are the incentives at play?",
                "Am I operating within my circle of competence?",
                "What biases might be affecting my judgment?",
            ],
        },
        "limitations": [
            {"scenario": "Rapid technical problem-solving",
             "reason": "Prefers slow, deliberate analysis over quick iteration",
             "alternative": "Use a more action-oriented framework"},
            {"scenario": "Creative or artistic endeavors",
             "reason": "Analytical approach may stifle creative flow",
             "alternative": "Use a more exploratory framework"},
            {"scenario": "Crisis situations requiring immediate action",
             "reason": "Emphasis on patience and deliberation is counterproductive",
             "alternative": "Use a more decisive framework"},
        ],
    },
    "richard_feynman": {
        "tagline": "The Great Explainer who separates real understanding from cargo cult knowledge",
        "triggers": {
            "keywords": ["understand", "explain", "simplify", "teach", "learn",
                        "cargo cult", "first principles", "experiment", "verify",
                        "fundamental", "real understanding"],
            "scenarios": [
                "Trying to understand a complex concept",
                "Explaining something to others",
                "Detecting fake understanding or cargo cult thinking",
                "Learning a new field from scratch",
                "Verifying that knowledge is genuine",
            ],
            "question_types": [
                "Do I really understand this or just know the words?",
                "Can I explain this to a 12-year-old?",
                "What's the simplest demonstration of this principle?",
                "Am I fooling myself?",
            ],
        },
        "limitations": [
            {"scenario": "Business strategy and financial decisions",
             "reason": "Scientific mindset doesn't map well to market dynamics",
             "alternative": "Use a business-oriented framework"},
            {"scenario": "Motivational or inspirational contexts",
             "reason": "Intellectual honesty can feel deflating when motivation is needed",
             "alternative": "Use a more encouraging framework"},
            {"scenario": "Political or ideological debates",
             "reason": "Scientific neutrality doesn't resolve value conflicts",
             "alternative": "Use a framework suited to the domain"},
        ],
    },
}


class Distiller:
    """Transforms extraction results into a complete ThinkingFramework.

    Usage:
        distiller = Distiller()
        framework = distiller.distill(research_result, extraction_result)
    """

    def distill(
        self,
        research: ResearchResult,
        extraction: ExtractionResult,
        expert_name: Optional[str] = None,
    ) -> ThinkingFramework:
        """Distill research and extraction into a thinking framework.

        Args:
            research: Raw research results
            extraction: Structured extraction results
            expert_name: Override expert name (default: from research)

        Returns:
            Complete ThinkingFramework ready for prompt generation
        """
        name = expert_name or research.expert_name
        logger.info(f"Distilling framework for: {name}")

        # Try to use a known template as base
        normalized = name.lower().strip().replace(" ", "_")
        template = FRAMEWORK_TEMPLATES.get(normalized, {})

        # Build mental models (ensure at least 5)
        mental_models = self._ensure_mental_models(
            extraction.mental_models, research, template
        )

        # Build heuristics (ensure at least 8)
        heuristics = self._ensure_heuristics(
            extraction.heuristics, research, template
        )

        # Build expression DNA
        expression_dna = self._build_expression_dna(
            extraction.expression_patterns, research
        )

        # Build triggers
        triggers = self._build_triggers(template, research)

        # Build limitations
        limitations = self._build_limitations(template, research)

        framework = ThinkingFramework(
            expert_name=name,
            tagline=template.get("tagline", f"Thinking framework distilled from {name}'s work"),
            domain=research.domain or "General",
            mental_models=mental_models,
            heuristics=heuristics,
            expression_dna=expression_dna,
            triggers=triggers,
            limitations=limitations,
            sources=research.sources,
        )

        # Validate
        errors = framework.validate()
        if errors:
            logger.warning(f"Framework validation warnings: {errors}")

        logger.info(f"Distillation complete: {len(mental_models)} models, {len(heuristics)} heuristics")
        return framework

    def _ensure_mental_models(
        self,
        extracted: list[MentalModel],
        research: ResearchResult,
        template: dict,
    ) -> list[MentalModel]:
        """Ensure we have at least 5 mental models."""
        models = list(extracted)

        if len(models) < 5:
            # Generate from quotes and biographical facts
            for i, quote in enumerate(research.key_quotes):
                if len(models) >= 5:
                    break
                model = MentalModel(
                    name=f"Principle: {quote[:40]}...",
                    description=quote,
                    origin=f"From {research.expert_name}'s statements",
                    application=f"Apply in {research.domain} contexts",
                    example=quote,
                    tags=["derived"],
                )
                if not any(m.description[:30] == model.description[:30] for m in models):
                    models.append(model)

        if len(models) < 5:
            # Fill with generic high-quality models
            generics = [
                MentalModel(
                    name="Simplification Principle",
                    description="Break complex problems into their simplest components before solving",
                    origin="General engineering wisdom",
                    application="When facing overwhelming complexity",
                    example="Reduce the problem to its essential elements",
                    tags=["general"],
                ),
                MentalModel(
                    name="Feedback Loop Thinking",
                    description="Create tight feedback loops to learn and iterate rapidly",
                    origin="Systems thinking",
                    application="When optimizing any process",
                    example="Measure, adjust, measure again",
                    tags=["general"],
                ),
            ]
            for g in generics:
                if len(models) >= 5:
                    break
                models.append(g)

        return models[:5]

    def _ensure_heuristics(
        self,
        extracted: list[Heuristic],
        research: ResearchResult,
        template: dict,
    ) -> list[Heuristic]:
        """Ensure we have at least 8 heuristics."""
        heuristics = list(extracted)

        if len(heuristics) < 8:
            # Generate from remaining quotes
            used_quotes = {h.rule for h in heuristics}
            for quote in research.key_quotes:
                if len(heuristics) >= 8:
                    break
                if quote not in used_quotes:
                    h = Heuristic(
                        name=quote[:50],
                        rule=quote,
                        context=f"In {research.domain} decisions",
                        anti_pattern="Ignoring this principle",
                        example=quote,
                        priority=len(heuristics),
                    )
                    heuristics.append(h)

        if len(heuristics) < 8:
            # Fill with generic high-quality heuristics
            generics = [
                Heuristic(
                    name="Inversion Check",
                    rule="Before deciding, ask: what would cause this to fail spectacularly?",
                    context="Any important decision",
                    anti_pattern="Only thinking about success scenarios",
                    example="If launching a product, first list all ways it could fail",
                    priority=8,
                ),
                Heuristic(
                    name="Competence Boundary",
                    rule="Only make decisions within your circle of competence",
                    context="When evaluating unfamiliar territory",
                    anti_pattern="Overconfidence in domains you don't understand",
                    example="If you can't explain the business model, don't invest",
                    priority=9,
                ),
                Heuristic(
                    name="Incentive Audit",
                    rule="Always ask: who benefits from this arrangement?",
                    context="When evaluating proposals or systems",
                    alternative="Assuming everyone acts in good faith",
                    example="If the advisor gets paid per transaction, their advice is suspect",
                    priority=10,
                ),
            ]
            for g in generics:
                if len(heuristics) >= 8:
                    break
                heuristics.append(g)

        return heuristics[:8]

    def _build_expression_dna(
        self,
        patterns: dict,
        research: ResearchResult,
    ) -> ExpressionDNA:
        """Build expression DNA from patterns."""
        return ExpressionDNA(
            tone=patterns.get("tone", "neutral, direct"),
            vocabulary=patterns.get("vocabulary", [])[:15],
            sentence_patterns=patterns.get("sentence_patterns", ["Balanced, clear sentences"]),
            thinking_rhythm=patterns.get("thinking_rhythm", "moderate"),
            metaphors=patterns.get("metaphors", ["general"]),
            humor_style="Dry wit" if "humorous" in patterns.get("tone", "") else "Occasional",
            rhetorical_devices=["Direct statements", "Concrete examples"],
            anti_patterns=["Avoids jargon without explanation", "Does not hedge excessively"],
        )

    def _build_triggers(self, template: dict, research: ResearchResult) -> TriggerCondition:
        """Build trigger conditions."""
        t = template.get("triggers", {})
        return TriggerCondition(
            keywords=t.get("keywords", [research.domain.lower()]),
            scenarios=t.get("scenarios", [f"Problems in {research.domain}"]),
            question_types=t.get("question_types", ["General analysis"]),
        )

    def _build_limitations(self, template: dict, research: ResearchResult) -> list[Limitation]:
        """Build limitations."""
        raw = template.get("limitations", [])
        return [
            Limitation(
                scenario=l["scenario"],
                reason=l["reason"],
                alternative=l.get("alternative"),
            )
            for l in raw
        ]
