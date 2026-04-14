from __future__ import annotations

from dataclasses import dataclass
import textwrap

from rich.align import Align
import rich.box
from rich.console import Console
from rich.console import Group
from rich.panel import Panel
from rich.table import Table
from rich.text import Text

from .models import Question, SessionResult


@dataclass(frozen=True)
class LayoutProfile:
    compact: bool
    panel_width: int
    footer_width: int
    horizontal_padding: int
    footer_horizontal_padding: int
    top_padding: int


def build_console() -> Console:
    return Console(highlight=False, soft_wrap=True)


def render_home_menu(console: Console) -> None:
    console.clear()

    title = Panel(
        Align.center(
            Text.from_markup(
                "[bold bright_white]Quiz Cram[/bold bright_white]\n"
                "[dim]Focused terminal drilling for fast review[/dim]"
            )
        ),
        border_style="bright_cyan",
        box=rich.box.ROUNDED,
        padding=(1, 4),
    )

    table = Table(
        title="Modes",
        title_style="bold bright_cyan",
        show_header=True,
        header_style="bold bright_white",
        box=rich.box.SIMPLE_HEAVY,
        padding=(0, 1),
    )
    table.add_column("Key", style="bold bright_cyan", justify="center", width=7)
    table.add_column("Mode", style="bold")
    table.add_column("Best For", style="dim")
    table.add_row("1", "Multiple Choice", "Fast graded reps with shuffled answers")
    table.add_row("2", "Short Answer", "Active recall with self-grading")
    table.add_row("3", "Wrong Questions", "Immediate repair on weak spots")
    table.add_row("4", "Hard Questions", "Pressure-test trouble items")
    table.add_row("5", "By Section", "Target a single topic block")
    table.add_row("6", "Mixed Full Review", "Exam-style sweep across everything")
    table.add_row("q", "Quit", "Leave the session")

    footer = Panel(
        "Choose a mode to start a focused session.",
        border_style="grey50",
        box=rich.box.ROUNDED,
        padding=(0, 2),
    )
    console.print(_center_scene(console, title, table, footer))


def render_question(
    console: Console,
    question: Question,
    index: int,
    total: int,
    mode_label: str = "Study Session",
) -> None:
    console.clear()

    profile = _layout_profile(console)
    header = _build_header(console, question, index, total, mode_label, profile)
    body = _build_question_body(question, profile)

    question_panel = Panel(
        body,
        title=f"Question {index} of {total}",
        title_align="left",
        subtitle=None if profile.compact else "Focus",
        subtitle_align="right",
        border_style="bright_cyan",
        box=rich.box.HEAVY,
        padding=(1, profile.horizontal_padding),
        width=profile.panel_width,
    )

    footer_text = _question_controls(question.kind, profile)
    footer = Panel(
        footer_text,
        title="Controls",
        border_style="grey50",
        box=rich.box.ROUNDED,
        padding=(0, profile.footer_horizontal_padding),
        width=profile.footer_width,
    )
    console.print(_center_scene(console, header, question_panel, footer))


def render_short_answer(console: Console, question: Question) -> None:
    console.clear()
    profile = _layout_profile(console)
    title = Panel(
        _wrap_text_block(
            question.prompt,
            _content_width(profile.panel_width, profile.horizontal_padding),
            style="bold bright_white",
        ),
        title="Prompt",
        border_style="bright_cyan",
        box=rich.box.ROUNDED,
        padding=(1, profile.horizontal_padding),
        width=profile.panel_width,
    )
    answer = Panel(
        _wrap_text_block(
            question.answer_text,
            _content_width(profile.panel_width, profile.horizontal_padding),
            style="bold white",
        ),
        title="Official Answer",
        border_style="green",
        box=rich.box.HEAVY,
        padding=(1, profile.horizontal_padding),
        width=profile.panel_width,
    )
    footer = Panel(
        _short_answer_controls(profile),
        border_style="grey50",
        box=rich.box.ROUNDED,
        padding=(0, profile.footer_horizontal_padding),
        width=profile.footer_width,
    )
    console.print(_center_scene(console, title, answer, footer))


def render_feedback(console: Console, correct: bool, question: Question) -> None:
    console.clear()
    if correct:
        console.print(
            _center_scene(
                console,
                Panel(
                    Text("Correct", justify="center", style="bold bright_white"),
                    title="Result",
                    border_style="green",
                    box=rich.box.HEAVY,
                    padding=(1, 6),
                    width=min(console.size.width - 12, 70),
                ),
                Panel(
                    "Press Enter for the next question.",
                    border_style="grey50",
                    box=rich.box.ROUNDED,
                    padding=(0, 2),
                    width=min(console.size.width - 20, 70),
                ),
            )
        )
        return

    extra = question.answer_text
    if question.kind == "mcq" and question.correct_choice_text:
        extra = question.correct_choice_text
    console.print(
        _center_scene(
            console,
            Panel(
                Text(f"Incorrect\n\nCorrect answer:\n{extra}", style="bold white"),
                title="Result",
                border_style="red",
                box=rich.box.HEAVY,
                padding=(1, 3),
                width=min(console.size.width - 12, 90),
            ),
            Panel(
                "Press Enter for the next question.",
                border_style="grey50",
                box=rich.box.ROUNDED,
                padding=(0, 2),
                width=min(console.size.width - 20, 70),
            ),
        )
    )


def render_summary(console: Console, result: SessionResult) -> None:
    console.clear()
    profile = _layout_profile(console)

    summary_table = Table(
        title="Session Summary",
        title_style="bold bright_magenta",
        show_header=True,
        header_style="bold bright_white",
        box=rich.box.SIMPLE_HEAVY,
    )
    summary_table.add_column("Section", ratio=3)
    summary_table.add_column("Correct", justify="right", style="green")
    summary_table.add_column("Wrong", justify="right", style="red")
    summary_table.add_column("Total", justify="right", style="bright_white")
    for section_title, stats in result.per_section.items():
        summary_table.add_row(
            section_title,
            str(stats["correct"]),
            str(stats["wrong"]),
            str(stats["total"]),
        )

    score = f"{result.correct_answers}/{result.total_questions}"
    accuracy = 0 if result.total_questions == 0 else round((result.correct_answers / result.total_questions) * 100)
    hero = Table.grid(expand=True)
    hero.add_column(justify="center")
    hero.add_column(justify="center")
    hero.add_column(justify="center")
    hero.add_row(
        _stat_panel("Score", score, "bright_cyan"),
        _stat_panel("Accuracy", f"{accuracy}%", "green"),
        _stat_panel("Wrong", str(len(result.wrong_question_ids)), "red"),
    )

    footer = Panel(
        "Redo Wrong [r]   •   Return Menu [m]   •   Quit [q]",
        title="Next Step",
        border_style="grey50",
        box=rich.box.ROUNDED,
        padding=(0, 2),
        width=min(profile.panel_width + 2, 100),
    )
    console.print(_center_scene(console, hero, summary_table, footer))


def _layout_profile(console: Console) -> LayoutProfile:
    width = console.size.width
    height = console.size.height
    compact = width <= 60 or height <= 20

    if compact:
        panel_width = max(min(width - 2, 72), 32)
        footer_width = max(min(width - 4, panel_width), 28)
        return LayoutProfile(
            compact=True,
            panel_width=panel_width,
            footer_width=footer_width,
            horizontal_padding=1,
            footer_horizontal_padding=1,
            top_padding=0,
        )

    panel_width = min(width - 6, 100)
    footer_width = min(width - 10, 100)
    return LayoutProfile(
        compact=False,
        panel_width=panel_width,
        footer_width=footer_width,
        horizontal_padding=3,
        footer_horizontal_padding=2,
        top_padding=max((height - 24) // 3, 1),
    )


def _build_header(
    console: Console,
    question: Question,
    index: int,
    total: int,
    mode_label: str,
    profile: LayoutProfile,
):
    progress = _progress_bar(index, total, width=24)
    meta = Table.grid(padding=(0, 1 if profile.compact else 2), expand=True)
    meta.add_column(ratio=1)
    meta.add_column(ratio=2)
    meta.add_column(justify="right", ratio=2)
    if profile.compact:
        meta.add_row(
            f"[bold bright_cyan]{mode_label}[/bold bright_cyan]",
            f"[bold white]{question.section_title}[/bold white]",
            f"[dim]Q {index}/{total}[/dim]",
        )
        meta.add_row(
            f"[dim]#{question.source_number}[/dim]",
            f"[dim]{question.kind.replace('_', ' ')}[/dim]",
            progress,
        )
    else:
        meta.add_row(
            f"[bold bright_cyan]{mode_label}[/bold bright_cyan]",
            f"[bold white]{question.section_title}[/bold white]",
            f"[dim]Question {index} of {total}[/dim]",
        )
        meta.add_row(
            f"[dim]Source #{question.source_number}[/dim]",
            f"[dim]Focus: one-screen view for the current prompt[/dim]",
            progress,
        )
    return Panel(
        meta,
        border_style="blue",
        box=rich.box.ROUNDED,
        padding=(0, 1),
        width=min(console.size.width, profile.panel_width + 2),
    )


def _build_question_body(question: Question, profile: LayoutProfile) -> Text:
    content_width = _content_width(profile.panel_width, profile.horizontal_padding)
    body = Text()
    body.append_text(_wrap_text_block(question.prompt, content_width, style="bold bright_white"))
    if question.kind != "mcq":
        return body

    for choice in question.choices:
        body.append("\n\n")
        body.append_text(
            _wrap_text_block(
                choice.text,
                content_width,
                style="white",
                initial_indent=f"{choice.id}  ",
                subsequent_indent=" " * 8,
                first_line_style="bold bright_cyan",
                first_line_prefix=choice.id,
            )
        )
    return body


def _question_controls(question_kind: str, profile: LayoutProfile) -> str:
    if question_kind == "mcq":
        if profile.compact:
            return "A-D/1-4, *=hard, q=quit"
        return "Answer: A-D or 1-4, append * to flag hard, q to quit"
    if profile.compact:
        return "Enter=reveal, k/m/h=grade, q=quit"
    return "Answer: Enter to reveal, then k = knew, m = missed, h = hard miss"


def _short_answer_controls(profile: LayoutProfile) -> str:
    if profile.compact:
        return "Enter=reveal, k/m/h=grade, q=quit"
    return "Grade yourself honestly: k = knew it, m = missed it, h = hard miss"


def _content_width(panel_width: int, horizontal_padding: int) -> int:
    return max(panel_width - 2 - (horizontal_padding * 2), 12)


def _wrap_text_block(
    value: str,
    width: int,
    *,
    style: str,
    initial_indent: str = "",
    subsequent_indent: str = "",
    first_line_style: str | None = None,
    first_line_prefix: str | None = None,
) -> Text:
    wrapper = textwrap.TextWrapper(
        width=max(width, 12),
        initial_indent=initial_indent,
        subsequent_indent=subsequent_indent,
        break_long_words=False,
        break_on_hyphens=False,
    )
    lines = wrapper.wrap(value) or [initial_indent.rstrip()]

    text = Text()
    for index, line in enumerate(lines):
        if index:
            text.append("\n")
        if first_line_prefix and first_line_style and index == 0 and line.startswith(initial_indent):
            text.append(first_line_prefix, style=first_line_style)
            text.append(line[len(first_line_prefix) :], style=style)
        else:
            text.append(line, style=style)
    return text


def _progress_bar(index: int, total: int, width: int = 20) -> Text:
    safe_total = max(total, 1)
    filled = round((index / safe_total) * width)
    filled = min(max(filled, 0), width)
    empty = width - filled
    bar = Text()
    bar.append("[" + "■" * filled, style="bright_cyan")
    bar.append("·" * empty + "]", style="grey50")
    return bar


def _stat_panel(label: str, value: str, border_style: str) -> Panel:
    body = Align.center(Text(f"{value}", style="bold bright_white"), vertical="middle")
    return Panel(
        body,
        title=label,
        border_style=border_style,
        box=rich.box.ROUNDED,
        padding=(1, 3),
        width=24,
    )


def _center_scene(console: Console, *renderables) -> Group:
    content = Group(*[Align.center(renderable) for renderable in renderables])
    profile = _layout_profile(console)
    top_padding = profile.top_padding
    return Group(Text("\n" * top_padding), content)
