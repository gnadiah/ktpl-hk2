import re
import unittest

from rich.console import Console

from quiz_app.models import Choice, Question, SessionResult
from quiz_app.render import render_home_menu, render_question, render_short_answer, render_summary


class RenderTests(unittest.TestCase):
    def test_home_menu_does_not_duplicate_multiple_choice_row(self) -> None:
        console = Console(record=True, width=100, force_terminal=False, color_system=None)

        render_home_menu(console)

        output = console.export_text()
        self.assertEqual(output.count("Multiple Choice"), 1)

    def test_question_screen_includes_header_and_controls(self) -> None:
        console = Console(record=True, width=100, force_terminal=False, color_system=None)
        question = Question(
            qid="mcq-1",
            kind="mcq",
            section_id="mcq-part-1",
            section_title="PHẦN 1: HÔN NHÂN VÀ GIA ĐÌNH",
            source_number=1,
            prompt="Theo quy định, độ tuổi kết hôn của nam và nữ là bao nhiêu?",
            answer_text="Nam từ đủ 20 tuổi trở lên, nữ từ đủ 18 tuổi trở lên.",
            choices=(
                Choice("A", "Nam đủ 18 tuổi, nữ đủ 16 tuổi."),
                Choice("B", "Nam từ đủ 20 tuổi trở lên, nữ từ đủ 18 tuổi trở lên."),
                Choice("C", "Nam đủ 20 tuổi, nữ đủ 20 tuổi."),
                Choice("D", "Nam đủ 18 tuổi, nữ đủ 18 tuổi."),
            ),
            correct_choice_text="Nam từ đủ 20 tuổi trở lên, nữ từ đủ 18 tuổi trở lên.",
            correct_choice_id="B",
        )

        render_question(console, question, index=2, total=5, mode_label="Multiple Choice")

        output = console.export_text()
        self.assertIn("Multiple Choice", output)
        self.assertIn("Question 2 of 5", output)
        self.assertIn("Focus", output)
        self.assertIn("Answer", output)

    def test_narrow_question_screen_uses_compact_copy_and_indents_wrapped_choices(self) -> None:
        console = Console(record=True, width=50, force_terminal=False, color_system=None, height=18)
        question = Question(
            qid="mcq-44",
            kind="mcq",
            section_id="mcq-part-5",
            section_title="PHẦN 5: PHÁP LUẬT QUỐC TẾ, WTO VÀ THƯƠNG MẠI",
            source_number=44,
            prompt="Khi một bên không thực hiện đúng hợp đồng, bên bị vi phạm có quyền:",
            answer_text="Yêu cầu bồi thường thiệt hại hoặc đình chỉ thực hiện hợp đồng.",
            choices=(
                Choice("A", "Xúc phạm danh dự của bên vi phạm."),
                Choice("B", "Yêu cầu bồi thường thiệt hại hoặc đình chỉ thực hiện hợp đồng."),
                Choice("C", "Tự ý thu hồi toàn bộ tài sản của bên kia mà không cần tòa án."),
                Choice("D", "Ép buộc người thân của bên vi phạm phải trả nợ thay."),
            ),
            correct_choice_text="Yêu cầu bồi thường thiệt hại hoặc đình chỉ thực hiện hợp đồng.",
            correct_choice_id="B",
        )

        render_question(console, question, index=1, total=10, mode_label="Mixed Full Review")

        output = console.export_text()
        self.assertNotIn("Focus: one-screen view for the current prompt", output)
        self.assertIn("A-D/1-4", output)
        self.assertRegex(
            output,
            re.compile(r"B  Yêu cầu bồi thường.*\n.*\s{8,}chỉ thực hiện hợp đồng\."),
        )

    def test_narrow_short_answer_screen_uses_compact_controls(self) -> None:
        console = Console(record=True, width=50, force_terminal=False, color_system=None, height=18)
        question = Question(
            qid="short-12",
            kind="short_answer",
            section_id="short-ii",
            section_title="II. QUYỀN VÀ NGHĨA VỤ TRONG HỌC TẬP",
            source_number=12,
            prompt="Nhà nước có chính sách gì để hỗ trợ học sinh có hoàn cảnh đặc biệt hoặc ở vùng khó khăn?",
            answer_text=(
                "Thực hiện trợ cấp và miễn, giảm học phí cho người khuyết tật, hộ nghèo, "
                "người dân tộc thiểu số vùng đặc biệt khó khăn."
            ),
        )

        render_short_answer(console, question)

        output = console.export_text()
        self.assertIn("Enter=reveal", output)
        self.assertNotIn("Grade yourself honestly", output)

    def test_summary_screen_surfaces_next_step_options(self) -> None:
        console = Console(record=True, width=100, force_terminal=False, color_system=None)
        result = SessionResult(
            total_questions=4,
            correct_answers=3,
            wrong_question_ids=["mcq-4"],
            per_section={
                "PHẦN 1: HÔN NHÂN VÀ GIA ĐÌNH": {"total": 4, "correct": 3, "wrong": 1}
            },
        )

        render_summary(console, result)

        output = console.export_text()
        self.assertIn("Session Summary", output)
        self.assertIn("Redo Wrong", output)
        self.assertIn("Return Menu", output)


if __name__ == "__main__":
    unittest.main()
