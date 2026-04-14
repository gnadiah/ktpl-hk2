# Adaptive Renderer And UV Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Make terminal rendering adapt better to long content and narrow terminals, clean up renderer structure, and switch project workflow documentation to `uv`.

**Architecture:** Keep existing quiz flow and data model intact, but refactor `quiz_app/render.py` around shared layout helpers and terminal-size-aware render profiles. Use test-first changes for rendering regressions, then update project metadata/docs to support `uv`-based installation and execution.

**Tech Stack:** Python 3.12, Rich, unittest, uv

---

## File Structure

- Modify: `quiz_app/render.py`
  - Centralize layout sizing, compact/regular scene profiles, and shared panel helpers.
- Modify: `quiz_app/cli.py`
  - Clean up small UI issues discovered during review if needed.
- Modify: `tests/test_render.py`
  - Add failing rendering tests for narrow terminals and long content.
- Modify: `README.md`
  - Replace install/run guidance with `uv`.
- Modify: `pyproject.toml`
  - Add basic `uv`-friendly dependency groups if useful for local workflow.

### Task 1: Reproduce The Rendering Problems With Tests

**Files:**
- Modify: `tests/test_render.py`
- Test: `tests/test_render.py`

- [ ] **Step 1: Write the failing tests**

Add tests that assert:
- the home menu does not duplicate the "1 / Multiple Choice" row
- narrow-terminal question screens avoid the overly verbose header phrasing
- long MCQ choices keep readable wrapped output
- long short-answer screens keep readable wrapped output

- [ ] **Step 2: Run tests to verify they fail**

Run: `python3 -m unittest tests.test_render -q`

Expected: at least one new assertion fails against the current renderer.

### Task 2: Refactor The Renderer For Adaptive Layout

**Files:**
- Modify: `quiz_app/render.py`
- Test: `tests/test_render.py`

- [ ] **Step 1: Write minimal implementation**

Refactor `quiz_app/render.py` to:
- derive a terminal profile from width/height
- use compact header/footer labels when space is constrained
- reduce redundant panel width logic
- render choices with hanging indentation
- remove the duplicate home-menu row

- [ ] **Step 2: Run tests to verify they pass**

Run: `python3 -m unittest tests.test_render -q`

Expected: rendering tests pass.

- [ ] **Step 3: Run the broader test suite**

Run: `python3 -m unittest discover -s tests -q`

Expected: full suite passes.

### Task 3: Update UV Workflow

**Files:**
- Modify: `README.md`
- Modify: `pyproject.toml`

- [ ] **Step 1: Update docs and metadata**

Document:
- `uv sync`
- `uv run quiz-cram`
- `uv run python -m quiz_app.cli`

Add any minimal dependency grouping needed for local dev tooling.

- [ ] **Step 2: Verify with uv**

Run:
- `uv sync`
- `uv run python -m unittest discover -s tests -q`

Expected: environment sync succeeds and tests still pass under `uv`.
