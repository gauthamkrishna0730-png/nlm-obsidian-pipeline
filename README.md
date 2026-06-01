# Claude × NotebookLM → Obsidian Pipeline

Automated pipeline that turns any dermatology topic into a deep, quiz-oriented Obsidian note — powered by Claude Code + Google NotebookLM.

## How it works

```
You say: "Topic: Lichen Sclerosus"
         ↓
Claude generates 6 quiz-oriented prompts
         ↓
Prompts auto-submitted to NotebookLM "Ask me anything" notebook (via Chrome MCP)
         ↓
Responses collected, cleaned, formatted
         ↓
Note saved to: Obsidian vault / claude X notebook LM trunk /
```

## Setup

1. **Clone this repo**
   ```bash
   git clone https://github.com/YOUR_USERNAME/nlm-obsidian-pipeline.git
   cd nlm-obsidian-pipeline
   ```

2. **Edit `config.py`** with your paths:
   ```python
   VAULT  = r"C:\path\to\your\ObsidianVault"
   TRUNK  = r"C:\path\to\your\ObsidianVault\claude X notebook LM trunk"
   NLM_NOTEBOOK_ID = "your-notebook-id-here"
   ```

3. **Install the Claude-in-Chrome extension** in Google Chrome
   - Needed for browser automation (submitting prompts to NotebookLM)

4. **Run Claude Code** (`claude` CLI) in this directory

## Usage

In Claude Code, simply say:
```
Topic: Pemphigus Vulgaris
```

Claude will handle everything end-to-end.

## Files

| File | Purpose |
|------|---------|
| `config.py` | Paths & settings — edit this for your machine |
| `topic_pipeline.py` | Core: prompt generation, note building, saving |
| `save_server.py` | Local HTTP server for browser→file transfer |
| `copy_from_downloads.py` | Fallback: copy from Chrome Downloads folder |
| `format_note.py` | Post-process: apply Obsidian heading/bullet style |

## Note format

Each note has 6 sections:

1. **Classification & Subtypes** — variants, HLA associations, epidemiology
2. **Pathogenesis** — molecular cascade, antibodies, cytokines
3. **Clinical Features** — named signs with mechanisms, distribution
4. **Diagnosis** — histology, DIF/IIF, IHC, TCR, differentials
5. **Treatment** — full ladder, doses, mechanisms, prognosis %
6. **High-Yield Exam Facts** — DOC, gold standard, buzzwords, exam traps

### Obsidian formatting

```markdown
#**Topic Name**

### **Section Name**

#### ***Sub-section***

- ***Label:*** inline content on same line
```

## Requirements

- Python 3.10+
- Google Chrome with [Claude-in-Chrome extension](https://claude.ai/download)
- Claude Code CLI
- Active NotebookLM notebook with your sources loaded

## Notes generated so far

- Parapsoriasis
- Lichen Sclerosus et Atrophicus
- Bacterial Vaginosis
