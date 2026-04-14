from __future__ import annotations

from pathlib import Path
import json

from .answer_key import resolve_mcq_answers
from .docx_parser import parse_questions_from_docx
from .models import Question


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DOCX_PATH = PROJECT_ROOT / "CÂU-HỎI-ÔN-TẬP.docx"
CACHE_PATH = Path(__file__).resolve().parent / "data" / "questions.json"


def load_questions(
    docx_path: Path | None = None,
    cache_path: Path | None = None,
) -> list[Question]:
    source_path = docx_path or DOCX_PATH
    resolved_cache_path = cache_path or CACHE_PATH

    if _cache_is_fresh(source_path, resolved_cache_path):
        return _load_from_cache(resolved_cache_path)

    questions = parse_questions_from_docx(source_path)
    resolved_answers = resolve_mcq_answers(questions)
    hydrated_questions = [
        question.with_updates(
            correct_choice_text=resolved_answers.get(question.source_number),
            correct_choice_id=_resolve_correct_choice_id(question, resolved_answers.get(question.source_number)),
            answer_text=resolved_answers.get(question.source_number, question.answer_text),
        )
        if question.kind == "mcq"
        else question
        for question in questions
    ]
    _write_cache(hydrated_questions, resolved_cache_path)
    return hydrated_questions


def _resolve_correct_choice_id(question: Question, correct_text: str | None) -> str | None:
    if question.kind != "mcq" or correct_text is None:
        return None
    for choice in question.choices:
        if choice.text == correct_text:
            return choice.id
    raise ValueError(f"Could not resolve correct choice ID for question {question.qid}.")


def _cache_is_fresh(docx_path: Path, cache_path: Path) -> bool:
    return cache_path.exists() and cache_path.stat().st_mtime >= docx_path.stat().st_mtime


def _load_from_cache(cache_path: Path) -> list[Question]:
    payload = json.loads(cache_path.read_text(encoding="utf-8"))
    return [Question.from_dict(item) for item in payload["questions"]]


def _write_cache(questions: list[Question], cache_path: Path) -> None:
    cache_path.parent.mkdir(parents=True, exist_ok=True)
    payload = {"questions": [question.to_dict() for question in questions]}
    cache_path.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
