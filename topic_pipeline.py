"""
topic_pipeline.py
─────────────────
Core pipeline for the Claude × NotebookLM → Obsidian trunk workflow.

Usage (called by Claude Code, not standalone):
  - generate_prompts(topic)  → list of 6 NLM-optimised prompts
  - build_note(topic, responses) → formatted markdown string
  - save_note(topic, content)    → writes to TRUNK, returns filepath
"""

import re
import os
from datetime import datetime
from config import TRUNK

# ─── Section titles ────────────────────────────────────────────────────────────

SECTION_TITLES = [
    "## Classification & Subtypes",
    "## Pathogenesis — Molecular & Immunological Detail",
    "## Clinical Features — Signs, Morphology & Variants",
    "## Diagnosis — Criteria, Investigations & Differentials",
    "## Treatment — Drugs, Mechanisms & Monitoring",
    "## High-Yield Exam Facts — Buzzwords, Mnemonics & One-Liners",
]

# ─── Prompt templates ──────────────────────────────────────────────────────────

PROMPT_TEMPLATES = [
    # 1. Classification
    "Give a complete, hierarchical classification of {topic} covering all recognised subtypes/variants. "
    "For each subtype state: the exact layer/structure affected, specific target antigen or receptor, "
    "key distinguishing clinical and histological features, and any eponymous names. "
    "Include epidemiology (age, sex, race predilection) and any strong HLA or genetic associations.",

    # 2. Pathogenesis
    "Explain the step-by-step molecular and immunological pathogenesis of {topic}. "
    "Include: specific antibody isotypes and their targets, exact molecular names (receptors, enzymes, "
    "cytokines), the cascade of events leading to tissue damage, and what animal/experimental models "
    "have confirmed. State which findings are pathognomonic at the molecular level.",

    # 3. Clinical Features
    "Describe ALL clinical signs and morphological features of {topic} in exam-level detail. "
    "For each named sign give: exact definition, mechanism, how to elicit it, and sensitivity/specificity if known. "
    "Cover mucosal vs cutaneous involvement, distribution patterns, evolution of lesions, and all named variants "
    "with their specific distinguishing features. Mention any associated systemic findings.",

    # 4. Diagnosis
    "Provide the complete diagnostic workup for {topic}: "
    "clinical criteria, histopathology findings (specific layer, cells, pattern), "
    "direct immunofluorescence pattern (antibody, complement, location), "
    "indirect immunofluorescence, ELISA/serology targets and titres, "
    "and any special stains or electron microscopy findings. "
    "Then list the key differentials and the single most discriminating feature for each.",

    # 5. Treatment
    "Detail the complete treatment of {topic}: "
    "first-line agents with exact mechanisms, dose ranges, and monitoring parameters; "
    "steroid-sparing and second-line agents with their specific indications; "
    "biologics or newer therapies with targets; "
    "treatment endpoints and how response is measured; "
    "prognosis and mortality figures with and without treatment. "
    "Include any contraindications or complications specific to this disease.",

    # 6. High-Yield
    "List every high-yield, exam-tested fact about {topic} as concise one-liners. "
    "Include: pathognomonic features, classic buzzword associations, specific numbers (%, ages, titres), "
    "mnemonics, what is 'MOST COMMON', 'FIRST LINE', 'GOLD STANDARD', 'DOC', "
    "common exam traps and confusers, and any recently changed guidelines or landmark trials. "
    "Format as a rapid-fire bullet list.",
]


def generate_prompts(topic: str) -> list[str]:
    """Return the 6 NLM prompts formatted for this specific topic."""
    return [t.format(topic=topic) for t in PROMPT_TEMPLATES]


# ─── Response cleaning ─────────────────────────────────────────────────────────

def clean_response(text: str) -> str:
    """Remove NLM UI artifacts and fix citation formatting."""
    # Fix broken citations: [1] 2\n → [1][2]
    text = re.sub(r'(\[\d+\]) (\d+)\n\.', r'\1[\2].', text)
    text = re.sub(r' (\d+)\n\.', r' [\1].', text)
    text = re.sub(r'(\[\d+\]) (\d+)\n', r'\1[\2]\n', text)
    text = re.sub(r' (\d{1,2})\n', r' [\1]\n', text)
    # Remove more_horiz UI artifact
    text = re.sub(r'\s*more_horiz\s*', ' ', text)
    # Remove horizontal separators
    text = re.sub(r'\n-{10,}\n', '\n\n', text)
    # Remove NLM filler openers (word-boundary safe)
    text = re.sub(r'Based on the provided sources?,?\s*(here is|this is)?\s*', '', text, flags=re.IGNORECASE)
    text = re.sub(r'\b(Here is|Below is)\b (the |a )?(complete |step-by-step |full )?', '', text)
    # Tidy spacing
    text = re.sub(r'\n{3,}', '\n\n', text)
    text = re.sub(r'[ \t]+$', '', text, flags=re.MULTILINE)
    return text.strip()


# ─── Note building ─────────────────────────────────────────────────────────────

def build_note(topic: str, responses: list[str]) -> str:
    """Assemble cleaned responses into a formatted Obsidian note."""
    lines = [f"#**{topic}**", ""]
    for i, resp in enumerate(responses):
        if resp.strip():
            title = SECTION_TITLES[i] if i < len(SECTION_TITLES) else f"## Section {i+1}"
            lines.append(title)
            lines.append("")
            lines.append(clean_response(resp))
            lines.append("")
    return "\n".join(lines)


# ─── Saving ────────────────────────────────────────────────────────────────────

def sanitize_filename(name: str) -> str:
    return re.sub(r'[\\/*?:"<>|]', "", name).strip()


def save_note(topic: str, content: str) -> str:
    """Write the note to the trunk folder. Returns the saved filepath."""
    os.makedirs(TRUNK, exist_ok=True)
    filename = sanitize_filename(topic) + ".md"
    filepath = os.path.join(TRUNK, filename)
    with open(filepath, "w", encoding="utf-8") as f:
        f.write(content)
    return filepath


# ─── CLI ───────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    import sys
    if len(sys.argv) < 3:
        print("Usage: python topic_pipeline.py <topic> <resp1|||resp2|||...>")
        sys.exit(1)
    topic = sys.argv[1]
    responses = sys.argv[2].split("|||")
    note = build_note(topic, responses)
    path = save_note(topic, note)
    print(f"✅ Saved: {path} ({len(note)} chars)")
