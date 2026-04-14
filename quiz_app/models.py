from __future__ import annotations

from dataclasses import asdict, dataclass, field, replace
from typing import Any, Literal


QuestionKind = Literal["short_answer", "mcq"]
SessionMode = Literal["short_answer", "mcq", "mixed"]


@dataclass(frozen=True)
class Choice:
    id: str
    text: str

    def to_dict(self) -> dict[str, str]:
        return asdict(self)

    @classmethod
    def from_dict(cls, payload: dict[str, str]) -> "Choice":
        return cls(id=payload["id"], text=payload["text"])


@dataclass(frozen=True)
class Question:
    qid: str
    kind: QuestionKind
    section_id: str
    section_title: str
    source_number: int
    prompt: str
    answer_text: str
    choices: tuple[Choice, ...] = ()
    correct_choice_text: str | None = None
    correct_choice_id: str | None = None

    def with_updates(self, **changes: Any) -> "Question":
        return replace(self, **changes)

    def to_dict(self) -> dict[str, Any]:
        payload = asdict(self)
        payload["choices"] = [choice.to_dict() for choice in self.choices]
        return payload

    @classmethod
    def from_dict(cls, payload: dict[str, Any]) -> "Question":
        return cls(
            qid=payload["qid"],
            kind=payload["kind"],
            section_id=payload["section_id"],
            section_title=payload["section_title"],
            source_number=payload["source_number"],
            prompt=payload["prompt"],
            answer_text=payload["answer_text"],
            choices=tuple(Choice.from_dict(choice) for choice in payload.get("choices", [])),
            correct_choice_text=payload.get("correct_choice_text"),
            correct_choice_id=payload.get("correct_choice_id"),
        )


@dataclass(frozen=True)
class SessionConfig:
    kind: SessionMode
    section_filter: str | None = None
    limit: int | None = None
    shuffle_questions: bool = True
    shuffle_choices: bool = True
    instant_feedback: bool = True
    wrong_only: bool = False
    hard_only: bool = False
    seed: int | None = None


@dataclass
class SessionResult:
    total_questions: int = 0
    correct_answers: int = 0
    wrong_question_ids: list[str] = field(default_factory=list)
    per_section: dict[str, dict[str, int]] = field(default_factory=dict)

    def record(self, section_title: str, question_id: str, correct: bool) -> None:
        self.total_questions += 1
        if correct:
            self.correct_answers += 1
        else:
            self.wrong_question_ids.append(question_id)

        stats = self.per_section.setdefault(section_title, {"total": 0, "correct": 0, "wrong": 0})
        stats["total"] += 1
        if correct:
            stats["correct"] += 1
        else:
            stats["wrong"] += 1
