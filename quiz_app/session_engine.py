from __future__ import annotations

from collections import OrderedDict
from random import Random

from .models import Choice, Question, SessionConfig, SessionResult
from .state import ProgressStore


LETTER_BY_INDEX = {1: "A", 2: "B", 3: "C", 4: "D"}
INDEX_BY_LETTER = {letter: index for index, letter in LETTER_BY_INDEX.items()}


def shuffle_question_choices(question: Question, rng: Random) -> Question:
    if question.kind != "mcq":
        return question

    shuffled_choices = list(question.choices)
    rng.shuffle(shuffled_choices)
    relabeled_choices = tuple(
        Choice(id=LETTER_BY_INDEX[index], text=choice.text)
        for index, choice in enumerate(shuffled_choices, start=1)
    )
    correct_choice_id = None
    for choice in relabeled_choices:
        if choice.text == question.correct_choice_text:
            correct_choice_id = choice.id
            break

    return question.with_updates(choices=relabeled_choices, correct_choice_id=correct_choice_id)


class SessionEngine:
    def __init__(
        self,
        questions: list[Question],
        config: SessionConfig,
        progress_store: ProgressStore,
    ) -> None:
        self.questions = questions
        self.config = config
        self.progress_store = progress_store
        self.rng = Random(config.seed)
        self._question_lookup = {question.qid: question for question in questions}
        self._retry_lookup: "OrderedDict[str, Question]" = OrderedDict()
        self._result = SessionResult()

    def build_question_set(self) -> list[Question]:
        selected = [question for question in self.questions if self._matches_mode(question)]

        if self.config.section_filter:
            selected = [
                question
                for question in selected
                if question.section_title == self.config.section_filter
            ]

        if self.config.wrong_only:
            wrong_ids = self.progress_store.wrong_question_ids()
            selected = [question for question in selected if question.qid in wrong_ids]

        if self.config.hard_only:
            hard_ids = self.progress_store.hard_question_ids()
            selected = [question for question in selected if question.qid in hard_ids]

        if self.config.shuffle_choices:
            selected = [
                shuffle_question_choices(question, self.rng) if question.kind == "mcq" else question
                for question in selected
            ]

        if self.config.shuffle_questions:
            self.rng.shuffle(selected)

        if self.config.limit is not None:
            selected = selected[: self.config.limit]

        return selected

    def record_mcq_answer(self, question: Question, response: str, hard: bool = False) -> bool:
        normalized = _normalize_mcq_response(response)
        correct = normalized == question.correct_choice_id
        self.progress_store.mark(question.qid, correct=correct, hard=hard)
        self._record(question, correct)
        return correct

    def record_short_answer(self, question: Question, knew: bool, hard: bool = False) -> bool:
        self.progress_store.mark(question.qid, correct=knew, hard=hard)
        self._record(question, knew)
        return knew

    def get_retry_questions(self) -> list[Question]:
        return list(self._retry_lookup.values())

    def get_result(self) -> SessionResult:
        return self._result

    def _matches_mode(self, question: Question) -> bool:
        if self.config.kind == "mixed":
            return True
        return question.kind == self.config.kind

    def _record(self, question: Question, correct: bool) -> None:
        self._result.record(question.section_title, question.qid, correct)
        if not correct:
            self._retry_lookup[question.qid] = question


def _normalize_mcq_response(value: str) -> str:
    candidate = value.strip().upper()
    if candidate.isdigit():
        numeric = int(candidate)
        if numeric in LETTER_BY_INDEX:
            return LETTER_BY_INDEX[numeric]
    if candidate in INDEX_BY_LETTER:
        return candidate
    return candidate
