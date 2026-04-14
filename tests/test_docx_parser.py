from pathlib import Path
import unittest

from quiz_app.docx_parser import parse_questions_from_docx


DOCX_PATH = Path(__file__).resolve().parents[1] / "CÂU-HỎI-ÔN-TẬP.docx"


class DocxParserTests(unittest.TestCase):
    def test_extracts_expected_question_totals(self) -> None:
        questions = parse_questions_from_docx(DOCX_PATH)

        short_answer = [question for question in questions if question.kind == "short_answer"]
        mcq = [question for question in questions if question.kind == "mcq"]

        self.assertEqual(len(questions), 100)
        self.assertEqual(len(short_answer), 50)
        self.assertEqual(len(mcq), 50)

    def test_preserves_section_counts(self) -> None:
        questions = parse_questions_from_docx(DOCX_PATH)

        counts = {}
        for question in questions:
            counts.setdefault(question.section_title, 0)
            counts[question.section_title] += 1

        self.assertEqual(
            counts,
            {
                "I. QUYỀN VÀ NGHĨA VỤ TRONG HÔN NHÂN VÀ GIA ĐÌNH": 7,
                "II. QUYỀN VÀ NGHĨA VỤ TRONG HỌC TẬP": 6,
                "III. BẢO VỆ SỨC KHỎE VÀ AN SINH XÃ HỘI": 7,
                "IV. DI SẢN VĂN HÓA, MÔI TRƯỜNG VÀ TÀI NGUYÊN": 7,
                "V. PHÁP LUẬT QUỐC TẾ VÀ CHỦ QUYỀN QUỐC GIA": 8,
                "VI. WTO VÀ HỢP ĐỒNG THƯƠNG MẠI QUỐC TẾ": 7,
                "VII. KINH DOANH, NỘP THUẾ VÀ SỞ HỮU TÀI SẢN": 8,
                "PHẦN 1: HÔN NHÂN VÀ GIA ĐÌNH": 10,
                "PHẦN 2: QUYỀN VÀ NGHĨA VỤ TRONG HỌC TẬP": 10,
                "PHẦN 3: BẢO VỆ SỨC KHỎE VÀ AN SINH XÃ HỘI": 10,
                "PHẦN 4: DI SẢN VĂN HÓA, MÔI TRƯỜNG VÀ TÀI NGUYÊN": 5,
                "PHẦN 5: PHÁP LUẬT QUỐC TẾ, WTO VÀ THƯƠNG MẠI": 9,
                "PHẦN 6: KINH DOANH, THUẾ VÀ SỞ HỮU TÀI SẢN": 6,
            },
        )

    def test_reconstructs_page_break_split_mcq_choice_text(self) -> None:
        questions = parse_questions_from_docx(DOCX_PATH)
        question_44 = next(
            question
            for question in questions
            if question.kind == "mcq" and question.source_number == 44
        )

        choice_b = next(choice for choice in question_44.choices if choice.id == "B")
        self.assertEqual(
            choice_b.text,
            "Yêu cầu bồi thường thiệt hại hoặc đình chỉ thực hiện hợp đồng.",
        )


if __name__ == "__main__":
    unittest.main()
