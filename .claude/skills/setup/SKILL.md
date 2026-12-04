---
name: setup
description: Create or verify the project's .venv and check the folder structure (data/raw, notebooks, scripts, reports). Use at the start of work, on a new machine, or when files land in the wrong place.
---

# Setup

## Purpose
Get the project into a known working state: a Python environment that runs the
project code, and files sitting in the agreed folders.

## Target structure
```
<project root>/
├── CLAUDE.md
├── requirements.txt
├── .venv/              environment, never edited by hand, never moved
├── data/
│   ├── raw/            source CSVs exactly as downloaded, read-only
│   ├── processed/      cleaned/derived data (created only when needed)
│   └── *.zip           original download archives
├── notebooks/          *.ipynb
├── scripts/            *.py
└── reports/            generated *.html reports
```

## Reads
- The project root listing (everything except `.claude/` and `.venv/`).
- `requirements.txt` if present.

## Writes
- `.venv/` in the project root.
- `requirements.txt`, only if missing and only after the user approves its contents.
- Moves of misplaced files, only after the user approves the move plan.
- Missing folders from the target structure (except `data/processed/`).

## Workflow
1. **Environment check.** If `.venv/` exists, run `.venv/bin/python --version`
   and `.venv/bin/python -c "import pandas, numpy"`. Report what works.
2. **Requirements.** If `requirements.txt` is missing, propose one (default:
   `pandas`, `numpy`, `matplotlib`, `ipykernel`) and wait for the yes before writing it.
3. **Install.** With `uv` available: `uv venv .venv` (only if missing), then
   `uv pip install --python .venv/bin/python -r requirements.txt`.
   Without `uv`: `python3 -m venv .venv` then `.venv/bin/pip install -r requirements.txt`.
   Verify by importing every package listed. Same failure twice: stop and report.
4. **Structure check.** Compare the tree with the target. List:
   - missing folders,
   - files outside their folder (CSV → `data/raw`, `.ipynb` → `notebooks`,
     `.py` → `scripts`, `.html` report → `reports`, `.zip` → `data`),
   - unknown files or folders that fit nowhere.
5. **Organize.** Create missing folders. For misplaced files, show the move plan as a
   table (from → to) and wait for the yes. Before moving a notebook or script, grep it
   for hard-coded paths and say which ones the move would break.
   Use `mv -n` (never overwrite). Remove a folder only if it is empty after the moves.
6. **Report.** Final tree, Python version, installed package versions, anything left
   unresolved, each tagged [high] / [med] / [guess].

## Never
- Delete, overwrite, or edit any data file, notebook, or script.
- Move anything without an approved plan.
- Install packages outside `.venv/` (no global or `--user` installs, no `sudo`).
- Put the environment or temp files anywhere but `.venv/` or the scratchpad.
- Add packages to `requirements.txt` that the user did not approve.
