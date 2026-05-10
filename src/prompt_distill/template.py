"""Template engine for PromptDistill.

Manages prompt template rendering and output generation.
Converts a ThinkingFramework into a usable prompt string.
"""

from __future__ import annotations

import logging
from pathlib import Path
from typing import Optional

import yaml

from .models import ThinkingFramework

logger = logging.getLogger(__name__)

# Default Jinja2-style template for prompt generation
DEFAULT_TEMPLATE = """# {expert_name} — Thinking Framework

> {tagline}

**Domain:** {domain}
**Version:** {version}

---

## Core Mental Models

{mental_models_section}

---

## Decision Heuristics

{heuristics_section}

---

## Expression DNA

**Tone:** {tone}
**Thinking Rhythm:** {thinking_rhythm}
**Humor Style:** {humor_style}

### Signature Vocabulary
{vocabulary_section}

### Sentence Patterns
{patterns_section}

### Recurring Metaphors
{metaphors_section}

### Rhetorical Devices
{devices_section}

### Anti-Patterns (Things to Avoid)
{anti_patterns_section}

---

## When to Use This Framework

### Trigger Keywords
{trigger_keywords}

### Best For These Scenarios
{trigger_scenarios}

### Works Well For These Question Types
{question_types}

---

## When NOT to Use This Framework

{limitations_section}

---

## How to Activate

When the user's question matches the triggers above, adopt this thinking framework:
1. Start with the most relevant **mental model** for the problem
2. Apply the **heuristics** as decision filters
3. Match the **expression DNA** — tone, vocabulary, rhythm
4. Be aware of the **limitations** — switch frameworks if needed

---

## Sources

{sources_section}
"""


class TemplateEngine:
    """Renders ThinkingFramework into prompt strings.

    Usage:
        engine = TemplateEngine()
        prompt = engine.render(framework)
    """

    def __init__(self, template_dir: Optional[Path] = None):
        self.template_dir = template_dir
        self._templates: dict[str, str] = {}

    def render(
        self,
        framework: ThinkingFramework,
        template_name: Optional[str] = None,
    ) -> str:
        """Render a framework into a prompt string.

        Args:
            framework: The thinking framework to render
            template_name: Optional name of a custom template to use

        Returns:
            Complete prompt string
        """
        template = self._load_template(template_name) if template_name else DEFAULT_TEMPLATE

        # Build sections
        mental_models_section = self._render_mental_models(framework)
        heuristics_section = self._render_heuristics(framework)
        vocabulary_section = self._render_list(framework.expression_dna.vocabulary, prefix="- ")
        patterns_section = self._render_list(framework.expression_dna.sentence_patterns, prefix="- ")
        metaphors_section = self._render_list(framework.expression_dna.metaphors, prefix="- ")
        devices_section = self._render_list(framework.expression_dna.rhetorical_devices, prefix="- ")
        anti_patterns_section = self._render_list(framework.expression_dna.anti_patterns, prefix="- ")
        trigger_keywords = self._render_list(framework.triggers.keywords, prefix="- ")
        trigger_scenarios = self._render_list(framework.triggers.scenarios, prefix="- ")
        question_types = self._render_list(framework.triggers.question_types, prefix="- ")
        limitations_section = self._render_limitations(framework)
        sources_section = self._render_sources(framework)

        # Fill template
        result = template.format(
            expert_name=framework.expert_name,
            tagline=framework.tagline,
            domain=framework.domain,
            version=framework.version,
            mental_models_section=mental_models_section,
            heuristics_section=heuristics_section,
            tone=framework.expression_dna.tone,
            thinking_rhythm=framework.expression_dna.thinking_rhythm,
            humor_style=framework.expression_dna.humor_style,
            vocabulary_section=vocabulary_section,
            patterns_section=patterns_section,
            metaphors_section=metaphors_section,
            devices_section=devices_section,
            anti_patterns_section=anti_patterns_section,
            trigger_keywords=trigger_keywords,
            trigger_scenarios=trigger_scenarios,
            question_types=question_types,
            limitations_section=limitations_section,
            sources_section=sources_section,
        )

        return result

    def render_to_file(
        self,
        framework: ThinkingFramework,
        output_path: Path,
        template_name: Optional[str] = None,
    ) -> Path:
        """Render framework to a file.

        Args:
            framework: The thinking framework to render
            output_path: Path to write the output
            template_name: Optional custom template name

        Returns:
            Path to the written file
        """
        content = self.render(framework, template_name)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(content, encoding="utf-8")
        logger.info(f"Rendered to: {output_path}")
        return output_path

    def _load_template(self, name: str) -> str:
        """Load a template by name."""
        if name in self._templates:
            return self._templates[name]

        if self.template_dir:
            path = self.template_dir / f"{name}.txt"
            if path.exists():
                self._templates[name] = path.read_text(encoding="utf-8")
                return self._templates[name]

        logger.warning(f"Template '{name}' not found, using default")
        return DEFAULT_TEMPLATE

    def _render_mental_models(self, framework: ThinkingFramework) -> str:
        """Render the mental models section."""
        lines = []
        for i, model in enumerate(framework.mental_models, 1):
            lines.append(f"### {i}. {model.name}\n")
            lines.append(f"**Description:** {model.description}\n")
            lines.append(f"**Origin:** {model.origin}\n")
            lines.append(f"**How to Apply:** {model.application}\n")
            lines.append(f"**Example:** {model.example}\n")
            if model.tags:
                lines.append(f"**Tags:** {', '.join(model.tags)}\n")
            lines.append("")
        return "\n".join(lines)

    def _render_heuristics(self, framework: ThinkingFramework) -> str:
        """Render the heuristics section."""
        lines = []
        for i, h in enumerate(framework.heuristics, 1):
            lines.append(f"### {i}. {h.name}\n")
            lines.append(f"**Rule:** {h.rule}\n")
            lines.append(f"**When to Apply:** {h.context}\n")
            lines.append(f"**Anti-Pattern:** {h.anti_pattern}\n")
            lines.append(f"**Example:** {h.example}\n")
            lines.append("")
        return "\n".join(lines)

    def _render_limitations(self, framework: ThinkingFramework) -> str:
        """Render the limitations section."""
        lines = []
        for lim in framework.limitations:
            lines.append(f"- **{lim.scenario}**")
            lines.append(f"  - Reason: {lim.reason}")
            if lim.alternative:
                lines.append(f"  - Alternative: {lim.alternative}")
            lines.append("")
        return "\n".join(lines) if lines else "- No specific limitations documented"

    def _render_sources(self, framework: ThinkingFramework) -> str:
        """Render the sources section."""
        if not framework.sources:
            return "- Distilled from public knowledge and expert statements"
        lines = []
        for s in framework.sources:
            line = f"- [{s.title}] ({s.source_type.value})"
            if s.url:
                line += f" — {s.url}"
            lines.append(line)
        return "\n".join(lines)

    @staticmethod
    def _render_list(items: list[str], prefix: str = "- ") -> str:
        """Render a list of items."""
        if not items:
            return f"{prefix}(none)"
        return "\n".join(f"{prefix}{item}" for item in items)


def load_yaml_template(path: Path) -> dict:
    """Load a YAML template file.

    Args:
        path: Path to YAML file

    Returns:
        Parsed YAML as dict
    """
    with open(path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)
