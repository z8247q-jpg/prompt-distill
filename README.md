# PromptDistill

```
 ____                       ____  _       _ _ _     _
|  _ \ _ __ ___  _ __  _   |  _ \(_) __ _(_) (_)___| |_
| |_) | '__/ _ \| '_ \| |  | | | | |/ _` | | | / __| __|
|  __/| | | (_) | |_) | |  | |_| | | (_| | | | \__ \ |_
|_|   |_|  \___/| .__/|_|  |____/|_|\__, |_|_|_|___/\__|
                |_|                  |___/
```

> **Every great mind has a pattern. PromptDistill extracts it.**

PromptDistill is a thinking framework distillation engine. It analyzes human experts' thinking patterns — their mental models, decision heuristics, and expression styles — and compresses them into structured, reusable prompt templates.

Input: a name or topic.
Output: a complete "thinking consultant" prompt.

---

## Why?

The best thinkers don't just have knowledge — they have **patterns**. Munger inverts. Musk decomposes to first principles. Feynman tests for cargo cult understanding. These patterns are learnable, extractable, and — with the right structure — reusable.

PromptDistill automates the extraction.

---

## How It Works

```
┌─────────────┐     ┌─────────────┐     ┌─────────────┐     ┌─────────────┐
│  RESEARCH   │ ──▶ │  EXTRACT    │ ──▶ │  DISTILL    │ ──▶ │   RENDER    │
│             │     │             │     │             │     │             │
│ Collect     │     │ Identify    │     │ Compress    │     │ Generate    │
│ raw data    │     │ patterns    │     │ into        │     │ structured  │
│ from        │     │ in mental   │     │ 5 models +  │     │ prompt      │
│ multiple    │     │ models,     │     │ 8 rules +   │     │ template    │
│ sources     │     │ heuristics, │     │ expression  │     │             │
│             │     │ expression  │     │ DNA         │     │             │
└─────────────┘     └─────────────┘     └─────────────┘     └─────────────┘
```

### Pipeline Stages

| Stage | Module | Input | Output |
|-------|--------|-------|--------|
| **Research** | `researcher.py` | Expert name/topic | Raw texts, quotes, biographical data |
| **Extract** | `extractor.py` | Research results | Mental models, heuristics, expression patterns |
| **Distill** | `distiller.py` | Extraction results | Complete `ThinkingFramework` |
| **Render** | `template.py` | Framework | Formatted prompt string |

---

## Quick Start

### Installation

```bash
pip install prompt-distill

# Or from source
git clone https://github.com/prompt-distill/prompt-distill.git
cd prompt-distill
pip install -e ".[dev]"
```

### CLI Usage

```bash
# Full pipeline: research → extract → distill → render
prompt-distill distill "Elon Musk" --output ./output/

# Just research (see raw data)
prompt-distill research "Charlie Munger"

# Extract and show intermediate results
prompt-distill extract "Richard Feynman"

# List built-in expert knowledge base
prompt-distill list-experts

# Render from a YAML template
prompt-distill render-yaml templates/elon_musk.yaml
```

### Python API

```python
from prompt_distill import Researcher, Extractor, Distiller, TemplateEngine

# Initialize the pipeline
researcher = Researcher()
extractor = Extractor()
distiller = Distiller()
engine = TemplateEngine()

# Run the full pipeline
research = researcher.research("Elon Musk")
extraction = extractor.extract(research)
framework = distiller.distill(research, extraction)
prompt = engine.render(framework)

print(prompt)

# Or save to file
engine.render_to_file(framework, Path("./output/musk_framework.md"))
```

### Custom Documents

```python
# Research from your own documents
documents = [
    Path("interview_transcript.txt").read_text(),
    Path("book_chapter.txt").read_text(),
    Path("speech_notes.txt").read_text(),
]

research = researcher.research_from_documents("My Expert", documents)
extraction = extractor.extract(research)
framework = distiller.distill(research, extraction)
```

---

## Output Format

Each distilled thinking framework contains:

### 5 Core Mental Models

The fundamental lenses through which the expert views the world.

```markdown
### 1. First Principles Thinking

**Description:** Break problems down to their fundamental physical truths,
then reason up from there. Never accept 'that's how it's done' as an answer.

**Origin:** Physics education and engineering practice

**How to Apply:** When facing a problem where conventional wisdom seems
wrong or costs seem too high

**Example:** SpaceX: Instead of accepting $65M per launch, Musk calculated
raw material costs at ~2% of price, then built rockets accordingly.
```

### 8 Decision Heuristics

Concrete rules of thumb for action.

```markdown
### 1. The Material Cost Check

**Rule:** Before accepting any cost, calculate the raw material cost.
If the ratio exceeds 5-10x, the process is broken.

**When to Apply:** Procurement, manufacturing, cost analysis

**Anti-Pattern:** Accepting vendor quotes without questioning the cost structure
```

### Expression DNA

The linguistic and stylistic fingerprint.

```markdown
**Tone:** Direct, technical, occasionally irreverent
**Thinking Rhythm:** Short bursts of intense analysis
**Signature Vocabulary:** first principles, exponentially, orders of magnitude
**Humor Style:** Dry, occasionally absurdist
```

### Trigger Conditions & Limitations

When to use — and when NOT to use — the framework.

---

## Built-in Templates

| Expert | Domain | Template |
|--------|--------|----------|
| **Elon Musk** | Technology & Engineering | `templates/elon_musk.yaml` |
| **Charlie Munger** | Investment & Mental Models | `templates/charlie_munger.yaml` |
| **Richard Feynman** | Physics & Scientific Thinking | `templates/richard_feynman.yaml` |

### Using YAML Templates

```python
from prompt_distill.template import load_yaml_template

data = load_yaml_template(Path("templates/elon_musk.yaml"))
print(data["expert_name"])  # "Elon Musk"
print(data["mental_models"][0]["name"])  # "First Principles Thinking"
```

---

## API Reference

### Researcher

```python
class Researcher:
    def research(self, query: str) -> ResearchResult
    def research_from_documents(self, expert_name: str, documents: list[str]) -> ResearchResult
    def list_known_experts(self) -> list[str]
```

### Extractor

```python
class Extractor:
    def extract(self, research: ResearchResult) -> ExtractionResult
```

### Distiller

```python
class Distiller:
    def distill(self, research: ResearchResult, extraction: ExtractionResult) -> ThinkingFramework
```

### TemplateEngine

```python
class TemplateEngine:
    def render(self, framework: ThinkingFramework, template_name: str | None = None) -> str
    def render_to_file(self, framework: ThinkingFramework, output_path: Path) -> Path
```

### Data Models

```python
@dataclass
class ThinkingFramework:
    expert_name: str
    tagline: str
    domain: str
    mental_models: list[MentalModel]  # 5 core models
    heuristics: list[Heuristic]       # 8 decision rules
    expression_dna: ExpressionDNA     # Linguistic fingerprint
    triggers: TriggerCondition        # When to activate
    limitations: list[Limitation]     # When NOT to use

@dataclass
class MentalModel:
    name: str
    description: str
    origin: str
    application: str
    example: str
    tags: list[str]

@dataclass
class Heuristic:
    name: str
    rule: str
    context: str
    anti_pattern: str
    example: str
    priority: int

@dataclass
class ExpressionDNA:
    tone: str
    vocabulary: list[str]
    sentence_patterns: list[str]
    thinking_rhythm: str
    metaphors: list[str]
    humor_style: str
    rhetorical_devices: list[str]
    anti_patterns: list[str]
```

---

## Architecture

```
src/prompt_distill/
├── __init__.py      # Package exports
├── models.py        # Data models (ThinkingFramework, MentalModel, etc.)
├── researcher.py    # Research module + built-in knowledge base
├── extractor.py     # Pattern extraction from raw text
├── distiller.py     # Framework assembly and validation
├── template.py      # Prompt rendering engine
└── cli.py           # Command-line interface
```

### Design Principles

1. **Pipeline Architecture** — Each stage is independent and testable
2. **Knowledge + Pattern Matching** — Combines structured knowledge bases with heuristic text analysis
3. **Validation-First** — Frameworks must pass structural validation (5 models, 8 rules)
4. **Extensible Templates** — YAML-based templates for easy customization

---

## Development

```bash
# Install dev dependencies
pip install -e ".[dev]"

# Run tests
pytest

# Run with coverage
pytest --cov=prompt_distill

# Lint
ruff check src/ tests/
```

---

## Examples

See the `examples/` directory for complete output examples:

- `examples/elon_musk_framework.md` — Full Musk thinking framework
- `examples/charlie_munger_framework.md` — Full Munger thinking framework
- `examples/richard_feynman_framework.md` — Full Feynman thinking framework

---

## Extending

### Adding a New Expert

1. **Knowledge Base** — Add an entry to `KNOWLEDGE_BASE` in `researcher.py`
2. **Framework Template** — Create a YAML file in `templates/`
3. **Custom Documents** — Use `research_from_documents()` with your own sources

### Custom Templates

Create a YAML file following the structure in `templates/`:

```yaml
expert_name: "Your Expert"
tagline: "One-line description"
domain: "Primary domain"
mental_models:
  - name: "Model Name"
    description: "What it is"
    origin: "Where it comes from"
    application: "When to use it"
    example: "Concrete example"
# ... (see templates/ for full schema)
```

---

## License

MIT — see [LICENSE](LICENSE)

---

## Contributing

1. Fork the repo
2. Create a feature branch
3. Add tests for new functionality
4. Ensure `pytest` passes
5. Submit a PR

---

## Acknowledgments

Built on the insight that great thinking is patterned — and patterns can be extracted.
