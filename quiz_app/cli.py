from __future__ import annotations

import argparse
from pathlib import Path
import sys

from rich.prompt import Prompt

from .data_store import PROJECT_ROOT, load_questions
from .models import Question, SessionConfig
from .render import (
    build_console,
    render_feedback,
    render_home_menu,
    render_question,
    render_short_answer,
    render_summary,
)
from .session_engine import SessionEngine
from .state import ProgressStore


STATE_PATH = PROJECT_ROOT / ".quiz_state" / "progress.json"
MODE_MAP = {"mcq": "mcq", "short": "short_answer", "mixed": "mixed"}
MODE_LABELS = {
    "mcq": "Multiple Choice",
    "short_answer": "Short Answer",
    "mixed": "Mixed Full Review",
}


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Cram-friendly terminal quiz app")
    parser.add_argument("--mode", choices=sorted(MODE_MAP), help="Run a quiz mode directly")
    parser.add_argument("--section", help="Filter to an exact section title")
    parser.add_argument("--limit", type=int, help="Limit the number of questions")
    parser.add_argument("--wrong-only", action="store_true", help="Study only recent misses")
    parser.add_argument("--hard-only", action="store_true", help="Study hard questions only")
    parser.add_argument("--seed", type=int, help="Seed for deterministic shuffling")
    parser.add_argument(
        "--no-choice-shuffle",
        action="store_true",
        help="Keep multiple-choice answers in their original order",
    )
    parser.add_argument(
        "--end-feedback",
        action="store_true",
        help="Disable per-question feedback and review at the end instead",
    )
    return parser.parse_args(argv)


def build_session_config(args: argparse.Namespace, questions: list[Question]) -> SessionConfig:
    if args.section:
        available_sections = {question.section_title for question in questions}
        if questions and args.section not in available_sections:
            raise ValueError(f"Unknown section: {args.section}")
        if not questions:
            raise ValueError(f"Unknown section: {args.section}")

    mode = MODE_MAP.get(args.mode or "mixed", "mixed")
    return SessionConfig(
        kind=mode,
        section_filter=args.section,
        limit=args.limit,
        shuffle_questions=True,
        shuffle_choices=not args.no_choice_shuffle,
        instant_feedback=not args.end_feedback,
        wrong_only=args.wrong_only,
        hard_only=args.hard_only,
        seed=args.seed,
    )


def main(argv: list[str] | None = None) -> int:
    console = build_console()
    questions = load_questions()
    progress_store = ProgressStore(STATE_PATH)
    args = parse_args(argv)

    if args.mode:
        config = build_session_config(args, questions)
        return _run_session(console, questions, progress_store, config)

    while True:
        render_home_menu(console)
        choice = Prompt.ask("Choose a mode").strip().lower()
        if choice == "q":
            return 0

        config = _interactive_config(console, choice, questions)
        if config is None:
            console.print("[red]Invalid selection.[/red]")
            continue

        status = _run_session(console, questions, progress_store, config)
        if status != 0:
            return status


def _interactive_config(
    console,
    menu_choice: str,
    questions: list[Question],
) -> SessionConfig | None:
    if menu_choice == "1":
        return SessionConfig(kind="mcq")
    if menu_choice == "2":
        return SessionConfig(kind="short_answer")
    if menu_choice == "3":
        return SessionConfig(kind="mixed", wrong_only=True)
    if menu_choice == "4":
        return SessionConfig(kind="mixed", hard_only=True)
    if menu_choice == "5":
        sections = sorted({question.section_title for question in questions})
        for index, section in enumerate(sections, start=1):
            console.print(f"{index}. {section}")
        selection = Prompt.ask("Section number").strip()
        if not selection.isdigit():
            return None
        section_index = int(selection) - 1
        if section_index < 0 or section_index >= len(sections):
            return None
        section = sections[section_index]
        section_kinds = {question.kind for question in questions if question.section_title == section}
        if section_kinds == {"mcq"}:
            kind = "mcq"
        elif section_kinds == {"short_answer"}:
            kind = "short_answer"
        else:
            kind = "mixed"
        return SessionConfig(kind=kind, section_filter=section)
    if menu_choice == "6":
        return SessionConfig(kind="mixed")
    return None


def _run_session(console, questions: list[Question], progress_store: ProgressStore, config: SessionConfig) -> int:
    engine = SessionEngine(questions=questions, config=config, progress_store=progress_store)
    selected = engine.build_question_set()
    if not selected:
        console.print("[yellow]No questions matched that mode yet.[/yellow]")
        return 0

    for index, question in enumerate(selected, start=1):
        render_question(
            console,
            question,
            index,
            len(selected),
            mode_label=MODE_LABELS.get(config.kind, "Study Session"),
        )
        if question.kind == "mcq":
            response = Prompt.ask("Answer (A-D, 1-4, q, append * to flag hard)").strip().lower()
            if response == "q":
                break
            hard = response.endswith("*")
            cleaned_response = response[:-1] if hard else response
            correct = engine.record_mcq_answer(question, cleaned_response, hard=hard)
            if config.instant_feedback:
                render_feedback(console, correct, question)
                Prompt.ask("Press Enter to continue", default="")
        else:
            response = Prompt.ask("Press Enter to reveal, or type q to quit", default="").strip().lower()
            if response == "q":
                break
            render_short_answer(console, question)
            outcome = Prompt.ask("Grade yourself (k = knew, m = missed, h = hard miss)").strip().lower()
            if outcome == "q":
                break
            knew = outcome == "k"
            hard = outcome == "h"
            correct = engine.record_short_answer(question, knew=knew, hard=hard)
            if config.instant_feedback:
                render_feedback(console, correct, question)
                Prompt.ask("Press Enter to continue", default="")

    result = engine.get_result()
    render_summary(console, result)

    retry_questions = engine.get_retry_questions()
    if retry_questions:
        next_step = Prompt.ask("Next (r = redo wrong, m = menu, q = quit)", default="m").strip().lower()
        if next_step == "r":
            retry_config = SessionConfig(
                kind=config.kind,
                section_filter=config.section_filter,
                shuffle_questions=True,
                shuffle_choices=config.shuffle_choices,
                instant_feedback=config.instant_feedback,
                seed=config.seed,
            )
            return _run_session(console, retry_questions, progress_store, retry_config)
        if next_step == "q":
            return 0
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
