# Quiz Cram

A terminal-based quiz app for `CÂU-HỎI-ÔN-TẬP.docx`, tuned for cramming instead of passive review.

## Features

- Parses the source `.docx` directly and validates the 50-question MC answer key
- Supports 50 short-answer prompts and 50 multiple-choice questions
- Shuffles question order every run
- Shuffles MC answers while keeping correctness mapped by answer text
- Lets you immediately redo missed questions after each take
- Persists weak-question history in `.quiz_state/progress.json`
- Offers `wrong-only`, `hard-only`, section drills, and mixed full-review runs
- Uses focused full-screen `rich` scenes with a stronger header, centered question card, and cleaner action footer

## Setup

```bash
uv sync
```

## Run

```bash
uv run python -m quiz_app.cli
```

Or use the package entrypoint:

```bash
uv run quiz-cram
```

## Useful Commands

```bash
uv run python -m quiz_app.cli --mode mcq --limit 10
uv run python -m quiz_app.cli --mode short --section "II. QUYỀN VÀ NGHĨA VỤ TRONG HỌC TẬP"
uv run python -m quiz_app.cli --mode mixed --wrong-only
uv run python -m quiz_app.cli --mode mixed --hard-only --seed 7
uv run python -m quiz_app.cli --mode mcq --end-feedback --no-choice-shuffle
```

## Test

```bash
uv run python -m unittest discover -s tests -q
```

## Notes

- The app caches parsed questions in `quiz_app/data/questions.json` for fast startup.
- If the `.docx` changes, the cache is regenerated automatically.
- Short-answer prompts are self-graded in v1.
