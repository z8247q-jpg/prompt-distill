"""Framework extractor for PromptDistill.

Extracts structured mental models, heuristics, and expression patterns
from raw research texts. This module uses pattern matching and heuristic
analysis to identify thinking frameworks.
"""

from __future__ import annotations

import logging
import re
from typing import Optional

from .models import (
    ExtractionResult,
    ExpressionDNA,
    Heuristic,
    MentalModel,
    ResearchResult,
)

logger = logging.getLogger(__name__)

# Patterns that signal mental model language
MENTAL_MODEL_SIGNALS = [
    r"the (?:key|first|most important) (?:principle|thing|step|idea)",
    r"(?:always|never|must) (?:start|begin|think|consider|remember)",
    r"(?:the|my) (?:approach|framework|method|philosophy) (?:is|was)",
    r"(?:I|you) (?:should|must|need to|have to) (?:always|first)",
    r"the (?:fundamental|core|basic|essential) (?:idea|concept|truth|law)",
    r"(?:think|reason|approach) (?:from|about|in terms of)",
    r"(?:the|a) (?:secret|trick|key) (?:is|to)",
]

# Patterns that signal heuristic rules
HEURISTIC_SIGNALS = [
    r"(?:if|when) .{5,40}(?:then|,)\s*(?:you|I|we|one) (?:should|must|can|will)",
    r"(?:never|always|don't) .{5,60}(?:if|when|because)",
    r"(?:the|my) (?:rule|principle|test) (?:is|was):?\s",
    r"(?:before|after|when) .{5,40},?\s*(?:always|never|make sure)",
    r"(?:I|we) (?:always|never|usually) .{10,60}(?:when|before|after)",
]

# Sentiment/stylistic markers
TONE_MARKERS = {
    "blunt": ["stupid", "idiotic", "nonsense", "ridiculous", "absurd", "crazy"],
    "technical": ["therefore", "consequently", "specifically", "precisely", "parameters"],
    "casual": ["look", "hey", "basically", "honestly", "literally", "kind of"],
    "philosophical": ["fundamentally", "essentially", "in the grand scheme", "ultimately"],
    "humorous": ["funny", "hilarious", "laugh", "joke", "ironic"],
    "passionate": ["amazing", "incredible", "wonderful", "beautiful", "love"],
}


class Extractor:
    """Extracts structured thinking frameworks from raw research.

    Usage:
        extractor = Extractor()
        result = extractor.extract(research_result)
    """

    def extract(self, research: ResearchResult) -> ExtractionResult:
        """Extract thinking framework components from research results.

        Args:
            research: Raw research results containing texts and quotes

        Returns:
            ExtractionResult with structured mental models, heuristics, etc.
        """
        logger.info(f"Extracting framework for: {research.expert_name}")

        all_text = "\n".join(research.raw_texts + research.key_quotes)

        mental_models = self._extract_mental_models(all_text, research)
        heuristics = self._extract_heuristics(all_text, research)
        expression_patterns = self._analyze_expression(all_text)

        # Extract raw insights (anything that doesn't fit neatly)
        raw_insights = self._extract_insights(all_text)

        result = ExtractionResult(
            mental_models=mental_models,
            heuristics=heuristics,
            expression_patterns=expression_patterns,
            raw_insights=raw_insights,
        )

        logger.info(
            f"Extraction complete: {len(mental_models)} models, "
            f"{len(heuristics)} heuristics"
        )
        return result

    def _extract_mental_models(self, text: str, research: ResearchResult) -> list[MentalModel]:
        """Extract mental models from text."""
        models = []

        # If we have known thinking patterns from knowledge base, use them
        normalized = research.expert_name.lower().strip().replace(" ", "_")
        from .researcher import KNOWLEDGE_BASE
        kb = KNOWLEDGE_BASE.get(normalized, {})
        patterns = kb.get("thinking_patterns", {})

        if patterns:
            for name, description in patterns.items():
                # Find related quotes
                related_quote = self._find_related_quote(description, research.key_quotes)
                models.append(MentalModel(
                    name=name.replace("_", " ").title(),
                    description=description,
                    origin=f"{research.expert_name}'s documented approach",
                    application=f"Apply when facing complex problems in {research.domain}",
                    example=related_quote or "See expert's documented work for examples",
                    tags=[research.domain.lower(), "core"],
                ))

        # Supplement with pattern-matched models from text
        for pattern in MENTAL_MODEL_SIGNALS:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                context = self._get_context(text, match.start(), 200)
                if not self._is_duplicate(context, models):
                    models.append(MentalModel(
                        name=f"Model from: {context[:50]}...",
                        description=context,
                        origin="Extracted from text",
                        application="Apply based on context",
                        example=context,
                        tags=["extracted"],
                    ))

        return models[:5]  # Return top 5

    def _extract_heuristics(self, text: str, research: ResearchResult) -> list[Heuristic]:
        """Extract decision heuristics from text."""
        heuristics = []

        # Pattern-based extraction
        for pattern in HEURISTIC_SIGNALS:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                rule_text = match.group(0).strip()
                if len(rule_text) > 15:  # Filter out noise
                    heuristics.append(Heuristic(
                        name=f"Rule: {rule_text[:40]}...",
                        rule=rule_text,
                        context="General decision-making",
                        anti_pattern="Doing the opposite without reason",
                        example=rule_text,
                        priority=len(heuristics),
                    ))

        # Extract from quotes as implicit heuristics
        for quote in research.key_quotes:
            if self._looks_like_heuristic(quote):
                heuristics.append(Heuristic(
                    name=quote[:50],
                    rule=quote,
                    context=f"In {research.domain} context",
                    anti_pattern="Ignoring this wisdom",
                    example=quote,
                    priority=len(heuristics),
                ))

        # Deduplicate
        seen = set()
        unique = []
        for h in heuristics:
            key = h.rule[:60].lower()
            if key not in seen:
                seen.add(key)
                unique.append(h)

        return unique[:8]  # Return top 8

    def _analyze_expression(self, text: str) -> dict:
        """Analyze linguistic and stylistic patterns."""
        text_lower = text.lower()
        words = text_lower.split()
        total_words = max(len(words), 1)

        # Detect tone
        tone_scores = {}
        for tone, markers in TONE_MARKERS.items():
            score = sum(1 for m in markers if m in text_lower)
            tone_scores[tone] = score

        dominant_tones = sorted(tone_scores.items(), key=lambda x: -x[1])[:3]
        tone = ", ".join(t for t, _ in dominant_tones) if dominant_tones else "neutral"

        # Find signature words (frequent distinctive words)
        stopwords = {"the", "a", "an", "is", "are", "was", "were", "be", "been",
                     "being", "have", "has", "had", "do", "does", "did", "will",
                     "would", "could", "should", "may", "might", "shall", "can",
                     "to", "of", "in", "for", "on", "with", "at", "by", "from",
                     "as", "into", "through", "during", "before", "after", "above",
                     "below", "between", "out", "off", "over", "under", "again",
                     "further", "then", "once", "and", "but", "or", "nor", "not",
                     "so", "if", "when", "while", "that", "this", "these", "those",
                     "it", "its", "i", "me", "my", "we", "our", "you", "your",
                     "he", "him", "his", "she", "her", "they", "them", "their",
                     "what", "which", "who", "whom", "how", "where", "why", "about",
                     "up", "down", "just", "very", "really", "think", "like", "know"}
        word_freq = {}
        for w in words:
            w = re.sub(r"[^a-z]", "", w)
            if w and w not in stopwords and len(w) > 2:
                word_freq[w] = word_freq.get(w, 0) + 1
        signature_words = sorted(word_freq.items(), key=lambda x: -x[1])[:15]
        vocabulary = [w for w, _ in signature_words]

        # Detect sentence patterns
        sentences = re.split(r"[.!?]+", text)
        sentence_lengths = [len(s.split()) for s in sentences if s.strip()]
        avg_length = sum(sentence_lengths) / max(len(sentence_lengths), 1)

        patterns = []
        if avg_length < 12:
            patterns.append("Short, punchy sentences")
        elif avg_length > 25:
            patterns.append("Long, complex sentences with nested clauses")
        else:
            patterns.append("Medium-length, balanced sentences")

        # Detect metaphor domains
        metaphor_domains = []
        domain_keywords = {
            "war/battle": ["fight", "battle", "war", "attack", "defend", "strateg"],
            "sports": ["game", "play", "team", "score", "win", "lose", "coach"],
            "nature/biology": ["evolve", "grow", "survive", "adapt", "ecosystem", "organic"],
            "engineering/building": ["build", "construct", "design", "system", "structure", "architecture"],
            "cooking/recipe": ["recipe", "ingredient", "mix", "blend", "cook", "taste"],
            "journey/path": ["path", "journey", "road", "direction", "destination", "mile"],
        }
        for domain, keywords in domain_keywords.items():
            if any(k in text_lower for k in keywords):
                metaphor_domains.append(domain)

        return {
            "tone": tone,
            "vocabulary": vocabulary,
            "sentence_patterns": patterns,
            "thinking_rhythm": "short bursts" if avg_length < 15 else "flowing narrative",
            "metaphors": metaphor_domains,
            "avg_sentence_length": round(avg_length, 1),
        }

    def _extract_insights(self, text: str) -> list[str]:
        """Extract raw insights that don't fit other categories."""
        insights = []
        # Look for distinctive statements
        sentences = re.split(r"[.!?]+", text)
        for s in sentences:
            s = s.strip()
            if 20 < len(s) < 200 and any(w in s.lower() for w in
                ["always", "never", "must", "important", "key", "secret",
                 "fundamental", "essentially", "basically", "honestly"]):
                insights.append(s)
        return insights[:10]

    def _find_related_quote(self, description: str, quotes: list[str]) -> Optional[str]:
        """Find a quote related to a mental model description."""
        desc_words = set(description.lower().split())
        best_quote = None
        best_score = 0
        for quote in quotes:
            quote_words = set(quote.lower().split())
            overlap = len(desc_words & quote_words)
            if overlap > best_score:
                best_score = overlap
                best_quote = quote
        return best_quote if best_score > 2 else None

    def _get_context(self, text: str, pos: int, radius: int) -> str:
        """Get surrounding context for a match."""
        start = max(0, pos - radius)
        end = min(len(text), pos + radius)
        return text[start:end].strip()

    def _is_duplicate(self, context: str, existing: list[MentalModel]) -> bool:
        """Check if a model is already captured."""
        context_lower = context.lower()
        for m in existing:
            if m.name.lower() in context_lower or context_lower in m.description.lower():
                return True
        return False

    def _looks_like_heuristic(self, text: str) -> bool:
        """Check if a quote looks like a decision heuristic."""
        heuristic_words = ["should", "must", "always", "never", "don't", "do",
                          "avoid", "focus", "remember", "make sure", "ensure",
                          "eliminate", "check", "before", "first", "best"]
        text_lower = text.lower()
        return any(w in text_lower for w in heuristic_words) and len(text) > 20
