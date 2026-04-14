from __future__ import annotations

from typing import Iterable

from .models import Question


ANSWER_KEY: dict[int, str] = {
    1: "B",
    2: "B",
    3: "C",
    4: "C",
    5: "C",
    6: "C",
    7: "B",
    8: "C",
    9: "B",
    10: "B",
    11: "B",
    12: "B",
    13: "C",
    14: "B",
    15: "B",
    16: "B",
    17: "B",
    18: "C",
    19: "B",
    20: "B",
    21: "B",
    22: "A",
    23: "B",
    24: "B",
    25: "B",
    26: "B",
    27: "B",
    28: "B",
    29: "B",
    30: "B",
    31: "B",
    32: "B",
    33: "B",
    34: "B",
    35: "B",
    36: "B",
    37: "B",
    38: "B",
    39: "B",
    40: "B",
    41: "B",
    42: "B",
    43: "B",
    44: "B",
    45: "B",
    46: "B",
    47: "B",
    48: "C",
    49: "B",
    50: "B",
}


def resolve_mcq_answers(questions: Iterable[Question]) -> dict[int, str]:
    mcq_questions = [question for question in questions if question.kind == "mcq"]
    seen_numbers = {question.source_number for question in mcq_questions}
    expected_numbers = set(range(1, 51))

    if seen_numbers != expected_numbers:
        missing = sorted(expected_numbers - seen_numbers)
        extra = sorted(seen_numbers - expected_numbers)
        raise ValueError(
            f"MCQ numbering mismatch. Missing: {missing or 'none'}, extra: {extra or 'none'}."
        )

    resolved: dict[int, str] = {}
    for question in mcq_questions:
        expected_choice = ANSWER_KEY.get(question.source_number)
        if expected_choice is None:
            raise ValueError(f"Missing answer key entry for MCQ {question.source_number}.")

        choice_map = {choice.id: choice.text for choice in question.choices}
        if expected_choice not in choice_map:
            raise ValueError(
                f"Question {question.source_number} does not have choice {expected_choice}."
            )
        resolved[question.source_number] = choice_map[expected_choice]

    return resolved
