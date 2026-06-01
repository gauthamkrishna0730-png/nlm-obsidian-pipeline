"""
format_note.py
──────────────
Post-process a raw note file: apply subheading highlighting,
bullet formatting, and citation cleanup to match the Obsidian style.

Usage: python format_note.py "path/to/Note.md"
       python format_note.py --topic "Lichen Sclerosus et Atrophicus"
"""

import re
import os
import sys
from config import TRUNK


# ─── Regex patterns ────────────────────────────────────────────────────────────

STANDALONE = re.compile(
    r'^(Overall Epidemiology.*|Hierarchical Classification.*'
    r'|[IVX]+\.\s+\w.*|A\.\s+\w.*|B\.\s+\w.*|C\.\s+\w.*'
    r'|Morphological Hallmarks.*|Genital-Specific.*|Extragenital.*'
    r'|[0-9]+\.\s+(Initiation|Humoral|Cellular|Oxidative|Fibrog|Progression'
    r'|First|Second|Third|When|Monitor|Prog|Cell of Origin|The "Clonal'
    r'|Phenotypic|Immuno|Chromosomal|Histopathology|Immunohisto|TCR|DIF|Key Diff).*'
    r'|Eponyms.*|Size Criteria|Histopathology.*|Clonality.*|Investigations.*'
    r'|Classic Buzzwords|Alternative Nomenclatures|Common Exam Traps'
    r'|The True Precursor.*|Distribution Pattern|Pathognomonic Molecular.*'
    r')$'
)

LABEL = re.compile(r'^([A-Z\'\(][A-Za-z0-9\s\-\&\'/\(\)\.]{2,60}):\s{1,3}(\S.{10,})$')


def apply_subheadings(text: str) -> str:
    lines = text.split('\n')
    out = []
    for line in lines:
        s = line.strip()
        if not s or line.startswith('#') or line.startswith('*') or line.startswith('-'):
            out.append(line)
            continue
        if STANDALONE.match(s):
            out.extend(['', f'***{s.rstrip(":")}***', ''])
            continue
        m = LABEL.match(s)
        if m:
            out.append(f'- ***{m.group(1).strip()}:*** {m.group(2).strip()}')
            out.append('')
            continue
        out.append(line)
    result = '\n'.join(out)
    result = re.sub(r'\n{3,}', '\n\n', result)
    return result


def format_file(filepath: str) -> None:
    with open(filepath, 'r', encoding='utf-8') as f:
        text = f.read()
    formatted = apply_subheadings(text)
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(formatted)
    print(f"✅ Formatted: {filepath}")


if __name__ == '__main__':
    if len(sys.argv) < 2:
        print("Usage: python format_note.py <filepath>")
        print("   or: python format_note.py --topic <topic name>")
        sys.exit(1)

    if sys.argv[1] == '--topic':
        topic = sys.argv[2]
        filepath = os.path.join(TRUNK, f"{topic}.md")
    else:
        filepath = sys.argv[1]

    if not os.path.exists(filepath):
        print(f"File not found: {filepath}")
        sys.exit(1)

    format_file(filepath)
