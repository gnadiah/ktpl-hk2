from pathlib import Path
import tempfile
import unittest

from quiz_app.answer_key import resolve_mcq_answers
from quiz_app.docx_parser import parse_questions_from_docx
from quiz_app.models import SessionConfig
from quiz_app.session_engine import SessionEngine
from quiz_app.state import ProgressStore


DOCX_PATH = Path(__file__).resolve().parents[1] / "CÂU-HỎI-ÔN-TẬP.docx"


class SessionEngineTests(unittest.TestCase):
    def setUp(self) -> None:
        self.questions = parse_questions_from_docx(DOCX_PATH)
        resolved = resolve_mcq_answers(self.questions)
        self.questions = [
            question.with_updates(correct_choice_text=resolved.get(question.source_number))
            if question.kind == "mcq"
            else question
            for question in self.questions
        ]
        self.temp_dir = tempfile.TemporaryDirectory()
        self.store = ProgressStore(Path(self.temp_dir.name) / "progress.json")

    def tearDown(self) -> None:
        self.temp_dir.cleanup()

    def test_wrong_mcq_answers_populate_retry_queue(self) -> None:
        engine = SessionEngine(
            questions=self.questions,
            config=SessionConfig(kind="mcq", limit=2, seed=3),
            progress_store=self.store,
        )

        selected = engine.build_question_set()
        first = selected[0]
        wrong_choice = next(
            choice.id for choice in first.choices if choice.text != first.correct_choice_text
        )

        self.assertFalse(engine.record_mcq_answer(first, wrong_choice))
        self.assertEqual([question.qid for question in engine.get_retry_questions()], [first.qid])

    def test_missed_short_answer_questions_populate_retry_queue(self) -> None:
        engine = SessionEngine(
            questions=self.questions,
            config=SessionConfig(kind="short_answer", limit=1, seed=11),
            progress_store=self.store,
        )

        selected = engine.build_question_set()
        self.assertFalse(engine.record_short_answer(selected[0], knew=False))
        self.assertEqual([question.qid for question in engine.get_retry_questions()], [selected[0].qid])

    def test_wrong_only_and_hard_only_filters_use_persistent_progress(self) -> None:
        short_question = next(question for question in self.questions if question.kind == "short_answer")
        mcq_question = next(question for question in self.questions if question.kind == "mcq")

        self.store.mark(short_question.qid, correct=False)
        self.store.mark(short_question.qid, correct=False)
        self.store.mark(mcq_question.qid, correct=True, hard=True)

        wrong_engine = SessionEngine(
            questions=self.questions,
            config=SessionConfig(kind="mixed", wrong_only=True),
            progress_store=self.store,
        )
        hard_engine = SessionEngine(
            questions=self.questions,
            config=SessionConfig(kind="mixed", hard_only=True),
            progress_store=self.store,
        )

        self.assertEqual(
            [question.qid for question in wrong_engine.build_question_set()],
            [short_question.qid],
        )
        self.assertEqual(
            {question.qid for question in hard_engine.build_question_set()},
            {short_question.qid, mcq_question.qid},
        )

    def test_session_result_tracks_per_section_stats(self) -> None:
        engine = SessionEngine(
            questions=self.questions,
            config=SessionConfig(kind="mcq", limit=2, seed=1, shuffle_questions=False),
            progress_store=self.store,
        )

        selected = engine.build_question_set()
        self.assertTrue(engine.record_mcq_answer(selected[0], selected[0].correct_choice_id))
        wrong_choice = next(
            choice.id for choice in selected[1].choices if choice.text != selected[1].correct_choice_text
        )
        self.assertFalse(engine.record_mcq_answer(selected[1], wrong_choice))

        result = engine.get_result()

        self.assertEqual(result.total_questions, 2)
        self.assertEqual(result.correct_answers, 1)
        self.assertEqual(result.wrong_question_ids, [selected[1].qid])
        self.assertIn(selected[0].section_title, result.per_section)


if __name__ == "__main__":
    unittest.main()
