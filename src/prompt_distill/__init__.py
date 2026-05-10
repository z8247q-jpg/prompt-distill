"""PromptDistill — Thinking Framework Distillation Engine.

Extracts structured thinking frameworks from expert knowledge,
producing reusable prompt templates for AI-assisted reasoning.

Usage:
    from prompt_distill import Researcher, Extractor, Distiller, TemplateEngine

    researcher = Researcher()
    extractor = Extractor()
    distiller = Distiller()
    engine = TemplateEngine()

    # Full pipeline
    research = researcher.research("Elon Musk")
    extraction = extractor.extract(research)
    framework = distiller.distill(research, extraction)
    prompt = engine.render(framework)
"""

__version__ = "0.1.0"

from .distiller import Distiller
from .extractor import Extractor
from .models import (
    ExtractionResult,
    ExpressionDNA,
    Heuristic,
    Limitation,
    MentalModel,
    ResearchResult,
    Source,
    SourceType,
    ThinkingFramework,
    TriggerCondition,
)
from .researcher import Researcher
from .template import TemplateEngine

__all__ = [
    "Distiller",
    "Extractor",
    "Researcher",
    "TemplateEngine",
    "ExtractionResult",
    "ExpressionDNA",
    "Heuristic",
    "Limitation",
    "MentalModel",
    "ResearchResult",
    "Source",
    "SourceType",
    "ThinkingFramework",
    "TriggerCondition",
]
