from __future__ import annotations

from pathlib import Path
import re
import zipfile
from xml.etree import ElementTree as ET

from .models import Choice, Question


W_NS = {"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main"}
SHORT_SECTION_PATTERN = re.compile(r"^[IVX]+\.\s")
MCQ_PATTERN = re.compile(
    r"^Câu\s+(\d+):\s*(.*?)\s+A\.\s(.*?)\s+B\.\s(.*?)\s+C\.\s(.*?)\s+D\.\s(.*)$"
)


def parse_questions_from_docx(path: str | Path) -> list[Question]:
    paragraphs = _read_paragraphs(Path(path))
    questions: list[Question] = []
    in_mcq_part = False
    current_section_title: str | None = None
    current_section_id: str | None = None
    short_number = 0
    index = 0

    while index < len(paragraphs):
        paragraph = paragraphs[index]
        if paragraph == "PHẦN II – CÂU HỎI ÔN TẬP TRẮC NGHIỆM":
            in_mcq_part = True
            current_section_title = None
            current_section_id = None
            index += 1
            continue

        if not in_mcq_part:
            if SHORT_SECTION_PATTERN.match(paragraph):
                current_section_title = paragraph
                current_section_id = _make_section_id("short", current_section_title)
                index += 1
                continue

            if paragraph.startswith("Câu hỏi:"):
                if not current_section_title or not current_section_id:
                    raise ValueError("Encountered short-answer question before a section header.")
                if index + 1 >= len(paragraphs) or not paragraphs[index + 1].startswith("Đáp án:"):
                    raise ValueError(f"Missing answer paragraph after short-answer prompt: {paragraph}")
                short_number += 1
                prompt = paragraph.removeprefix("Câu hỏi:").strip()
                answer = paragraphs[index + 1].removeprefix("Đáp án:").strip()
                questions.append(
                    Question(
                        qid=f"short-{short_number}",
                        kind="short_answer",
                        section_id=current_section_id,
                        section_title=current_section_title,
                        source_number=short_number,
                        prompt=_normalize_text(prompt),
                        answer_text=_normalize_text(answer),
                    )
                )
                index += 2
                continue

            index += 1
            continue

        if paragraph.startswith("PHẦN ") and ":" in paragraph:
            current_section_title = paragraph
            current_section_id = _make_section_id("mcq", current_section_title)
            index += 1
            continue

        if paragraph.startswith("Câu "):
            if not current_section_title or not current_section_id:
                raise ValueError("Encountered MCQ before a section header.")
            questions.append(_parse_mcq(paragraph, current_section_id, current_section_title))
        index += 1

    _validate_question_totals(questions)
    return questions


def _parse_mcq(paragraph: str, section_id: str, section_title: str) -> Question:
    match = MCQ_PATTERN.match(paragraph)
    if not match:
        raise ValueError(f"Unable to parse MCQ paragraph: {paragraph}")

    number = int(match.group(1))
    prompt = _normalize_text(match.group(2))
    choices = tuple(
        Choice(id=label, text=_normalize_text(text))
        for label, text in zip(("A", "B", "C", "D"), match.groups()[2:], strict=True)
    )
    return Question(
        qid=f"mcq-{number}",
        kind="mcq",
        section_id=section_id,
        section_title=section_title,
        source_number=number,
        prompt=prompt,
        answer_text="",
        choices=choices,
    )


def _read_paragraphs(path: Path) -> list[str]:
    with zipfile.ZipFile(path) as archive:
        xml_bytes = archive.read("word/document.xml")

    root = ET.fromstring(xml_bytes)
    paragraphs: list[str] = []
    for paragraph in root.findall(".//w:body/w:p", W_NS):
        text = "".join(node.text or "" for node in paragraph.findall(".//w:t", W_NS))
        normalized = _normalize_text(text)
        if normalized:
            paragraphs.append(normalized)
    return paragraphs


def _normalize_text(value: str) -> str:
    value = value.replace("\xa0", " ")
    value = re.sub(r"\s+", " ", value)
    return value.strip()


def _make_section_id(prefix: str, title: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")
    return f"{prefix}-{slug}"


def _validate_question_totals(questions: list[Question]) -> None:
    short_count = sum(1 for question in questions if question.kind == "short_answer")
    mcq_count = sum(1 for question in questions if question.kind == "mcq")
    if short_count != 50 or mcq_count != 50:
        raise ValueError(
            f"Expected 50 short-answer and 50 MCQ questions, got {short_count} and {mcq_count}."
        )
