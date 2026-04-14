from pathlib import Path
import random
import unittest

from quiz_app.answer_key import ANSWER_KEY, resolve_mcq_answers
from quiz_app.docx_parser import parse_questions_from_docx
from quiz_app.session_engine import shuffle_question_choices


DOCX_PATH = Path(__file__).resolve().parents[1] / "CÂU-HỎI-ÔN-TẬP.docx"


class AnswerKeyValidationTests(unittest.TestCase):
    def test_resolves_all_mcq_answers_from_validated_key(self) -> None:
        questions = parse_questions_from_docx(DOCX_PATH)
        resolved = resolve_mcq_answers(questions)

        self.assertEqual(len(resolved), 50)
        self.assertEqual(
            resolved[1],
            "Nam từ đủ 20 tuổi trở lên, nữ từ đủ 18 tuổi trở lên.",
        )
        self.assertEqual(resolved[22], "Được giữ bí mật thông tin trong hồ sơ bệnh án.")
        self.assertEqual(
            resolved[48],
            "Quyền chuyển giao quyền sở hữu hoặc tiêu hủy tài sản.",
        )
        self.assertEqual(
            resolved[50],
            "Khi được chủ sở hữu ủy quyền quản lý thông qua giao dịch dân sự.",
        )

    def test_shuffle_keeps_correct_answer_by_text_not_original_letter(self) -> None:
        questions = parse_questions_from_docx(DOCX_PATH)
        resolved = resolve_mcq_answers(questions)
        question = next(
            item for item in questions if item.kind == "mcq" and item.source_number == 22
        )
        question = question.with_updates(correct_choice_text=resolved[22])
        original_order = [choice.text for choice in question.choices]

        shuffled = shuffle_question_choices(question, random.Random(7))

        self.assertEqual(
            shuffled.correct_choice_text,
            "Được giữ bí mật thông tin trong hồ sơ bệnh án.",
        )
        correct_choice = next(
            choice for choice in shuffled.choices if choice.text == shuffled.correct_choice_text
        )
        self.assertEqual(shuffled.correct_choice_id, correct_choice.id)
        self.assertNotEqual([choice.text for choice in shuffled.choices], original_order)
        self.assertEqual(ANSWER_KEY[22], "A")


if __name__ == "__main__":
    unittest.main()
