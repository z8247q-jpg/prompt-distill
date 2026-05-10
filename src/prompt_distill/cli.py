"""CLI entry point for PromptDistill.

Usage:
    prompt-distill research "Elon Musk"
    prompt-distill distill "Elon Musk" --output ./output/
    prompt-distill list-experts
"""

from __future__ import annotations

import argparse
import logging
import sys
from pathlib import Path

from .distiller import Distiller
from .extractor import Extractor
from .models import ThinkingFramework
from .researcher import Researcher
from .template import TemplateEngine


def setup_logging(verbose: bool = False) -> None:
    """Configure logging."""
    level = logging.DEBUG if verbose else logging.INFO
    logging.basicConfig(
        level=level,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        datefmt="%H:%M:%S",
    )


def cmd_distill(args: argparse.Namespace) -> None:
    """Full pipeline: research -> extract -> distill -> render."""
    setup_logging(args.verbose)

    researcher = Researcher()
    extractor = Extractor()
    distiller = Distiller()
    engine = TemplateEngine()

    # Research
    print(f"Researching: {args.expert}...")
    if args.documents:
        docs = []
        for doc_path in args.documents:
            p = Path(doc_path)
            if p.exists():
                docs.append(p.read_text(encoding="utf-8"))
            else:
                print(f"Warning: Document not found: {doc_path}")
        research = researcher.research_from_documents(args.expert, docs)
    else:
        research = researcher.research(args.expert)

    print(f"  Found: {len(research.key_quotes)} quotes, {len(research.raw_texts)} texts")

    # Extract
    print("Extracting thinking patterns...")
    extraction = extractor.extract(research)
    print(f"  Found: {len(extraction.mental_models)} mental models, {len(extraction.heuristics)} heuristics")

    # Distill
    print("Distilling framework...")
    framework = distiller.distill(research, extraction)

    # Render
    output_dir = Path(args.output) if args.output else Path("./output")
    output_dir.mkdir(parents=True, exist_ok=True)

    safe_name = framework.expert_name.lower().replace(" ", "_").replace("-", "_")
    output_path = output_dir / f"{safe_name}_thinking_framework.md"

    print(f"Rendering to: {output_path}")
    engine.render_to_file(framework, output_path)

    # Also save as YAML
    yaml_path = output_dir / f"{safe_name}_framework.yaml"
    _save_framework_yaml(framework, yaml_path)
    print(f"YAML saved to: {yaml_path}")

    print(f"\nDone! Framework for {framework.expert_name} generated.")
    print(f"  Mental models: {len(framework.mental_models)}")
    print(f"  Heuristics: {len(framework.heuristics)}")
    print(f"  Tone: {framework.expression_dna.tone}")


def cmd_research(args: argparse.Namespace) -> None:
    """Research an expert and show raw results."""
    setup_logging(args.verbose)

    researcher = Researcher()
    result = researcher.research(args.expert)

    print(f"\n=== Research Results for {result.expert_name} ===")
    print(f"Domain: {result.domain}")
    print(f"\nBiographical Facts:")
    for fact in result.biographical_facts:
        print(f"  - {fact}")
    print(f"\nKey Quotes ({len(result.key_quotes)}):")
    for quote in result.key_quotes:
        print(f'  "{quote}"')
    print(f"\nSources ({len(result.sources)}):")
    for source in result.sources:
        print(f"  - [{source.source_type.value}] {source.title}")


def cmd_extract(args: argparse.Namespace) -> None:
    """Research and extract, showing intermediate results."""
    setup_logging(args.verbose)

    researcher = Researcher()
    extractor = Extractor()

    research = researcher.research(args.expert)
    extraction = extractor.extract(research)

    print(f"\n=== Extraction Results for {research.expert_name} ===")
    print(f"\nMental Models ({len(extraction.mental_models)}):")
    for m in extraction.mental_models:
        print(f"  [{m.name}] {m.description[:80]}...")
    print(f"\nHeuristics ({len(extraction.heuristics)}):")
    for h in extraction.heuristics:
        print(f"  [{h.name[:40]}] {h.rule[:60]}...")
    print(f"\nExpression Patterns:")
    for k, v in extraction.expression_patterns.items():
        if isinstance(v, list):
            print(f"  {k}: {', '.join(str(x) for x in v[:5])}")
        else:
            print(f"  {k}: {v}")


def cmd_list_experts(args: argparse.Namespace) -> None:
    """List all experts in the built-in knowledge base."""
    researcher = Researcher()
    experts = researcher.list_known_experts()
    print("\nBuilt-in Expert Knowledge Base:")
    for name in experts:
        print(f"  - {name}")
    print(f"\nTotal: {len(experts)} experts")
    print("\nYou can also research any expert by name — the system will")
    print("attempt to find information from available sources.")


def cmd_render_yaml(args: argparse.Namespace) -> None:
    """Render a YAML template into a prompt."""
    setup_logging(args.verbose)

    from .template import load_yaml_template
    path = Path(args.yaml_file)
    if not path.exists():
        print(f"Error: File not found: {path}")
        sys.exit(1)

    data = load_yaml_template(path)
    print(f"Loaded template: {data.get('expert_name', 'Unknown')}")
    print(f"Domain: {data.get('domain', 'Unknown')}")
    # Full rendering from YAML would require converting to ThinkingFramework
    # For now, just display the raw data
    print(f"\nMental Models: {len(data.get('mental_models', []))}")
    print(f"Heuristics: {len(data.get('heuristics', []))}")


def _save_framework_yaml(framework: ThinkingFramework, path: Path) -> None:
    """Save framework as YAML."""
    import yaml

    data = {
        "expert_name": framework.expert_name,
        "tagline": framework.tagline,
        "domain": framework.domain,
        "version": framework.version,
        "mental_models": [
            {
                "name": m.name,
                "description": m.description,
                "origin": m.origin,
                "application": m.application,
                "example": m.example,
                "tags": m.tags,
            }
            for m in framework.mental_models
        ],
        "heuristics": [
            {
                "name": h.name,
                "rule": h.rule,
                "context": h.context,
                "anti_pattern": h.anti_pattern,
                "example": h.example,
            }
            for h in framework.heuristics
        ],
        "expression_dna": {
            "tone": framework.expression_dna.tone,
            "vocabulary": framework.expression_dna.vocabulary,
            "sentence_patterns": framework.expression_dna.sentence_patterns,
            "thinking_rhythm": framework.expression_dna.thinking_rhythm,
            "metaphors": framework.expression_dna.metaphors,
            "humor_style": framework.expression_dna.humor_style,
            "rhetorical_devices": framework.expression_dna.rhetorical_devices,
            "anti_patterns": framework.expression_dna.anti_patterns,
        },
        "triggers": {
            "keywords": framework.triggers.keywords,
            "scenarios": framework.triggers.scenarios,
            "question_types": framework.triggers.question_types,
        },
        "limitations": [
            {
                "scenario": l.scenario,
                "reason": l.reason,
                "alternative": l.alternative,
            }
            for l in framework.limitations
        ],
    }

    with open(path, "w", encoding="utf-8") as f:
        yaml.dump(data, f, default_flow_style=False, allow_unicode=True, sort_keys=False)


def main(argv: list[str] | None = None) -> None:
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        prog="prompt-distill",
        description="PromptDistill — Thinking Framework Distillation Engine",
    )
    parser.add_argument("-v", "--verbose", action="store_true", help="Enable verbose logging")

    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    # distill command
    p_distill = subparsers.add_parser("distill", help="Full pipeline: research -> extract -> distill -> render")
    p_distill.add_argument("expert", help="Expert name or topic to research")
    p_distill.add_argument("-o", "--output", help="Output directory (default: ./output)")
    p_distill.add_argument("-d", "--documents", nargs="*", help="Paths to documents about the expert")
    p_distill.set_defaults(func=cmd_distill)

    # research command
    p_research = subparsers.add_parser("research", help="Research an expert and show raw results")
    p_research.add_argument("expert", help="Expert name to research")
    p_research.set_defaults(func=cmd_research)

    # extract command
    p_extract = subparsers.add_parser("extract", help="Research and extract, showing intermediate results")
    p_extract.add_argument("expert", help="Expert name to research")
    p_extract.set_defaults(func=cmd_extract)

    # list-experts command
    p_list = subparsers.add_parser("list-experts", help="List built-in expert knowledge base")
    p_list.set_defaults(func=cmd_list_experts)

    # render-yaml command
    p_render = subparsers.add_parser("render-yaml", help="Render a YAML template into a prompt")
    p_render.add_argument("yaml_file", help="Path to YAML template file")
    p_render.set_defaults(func=cmd_render_yaml)

    args = parser.parse_args(argv)

    if not args.command:
        parser.print_help()
        sys.exit(1)

    args.func(args)


if __name__ == "__main__":
    main()
