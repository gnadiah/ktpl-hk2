import unittest

from quiz_app.cli import build_session_config, parse_args
from quiz_app.models import Question


class CliConfigTests(unittest.TestCase):
    def test_parse_args_supports_cram_flags(self) -> None:
        args = parse_args(
            [
                "--mode",
                "mcq",
                "--section",
                "PHẦN 1: HÔN NHÂN VÀ GIA ĐÌNH",
                "--limit",
                "10",
                "--wrong-only",
                "--seed",
                "9",
                "--no-choice-shuffle",
                "--end-feedback",
            ]
        )

        self.assertEqual(args.mode, "mcq")
        self.assertEqual(args.section, "PHẦN 1: HÔN NHÂN VÀ GIA ĐÌNH")
        self.assertEqual(args.limit, 10)
        self.assertTrue(args.wrong_only)
        self.assertEqual(args.seed, 9)
        self.assertTrue(args.no_choice_shuffle)
        self.assertTrue(args.end_feedback)

    def test_build_session_config_rejects_unknown_section(self) -> None:
        args = parse_args(["--mode", "mcq", "--section", "Missing Section"])

        with self.assertRaisesRegex(ValueError, "Unknown section"):
            build_session_config(args, questions=[])

    def test_build_session_config_maps_flags_to_defaults(self) -> None:
        args = parse_args(["--mode", "mixed", "--hard-only"])
        config = build_session_config(args, questions=[])

        self.assertEqual(config.kind, "mixed")
        self.assertTrue(config.hard_only)
        self.assertTrue(config.shuffle_questions)
        self.assertTrue(config.shuffle_choices)
        self.assertTrue(config.instant_feedback)


if __name__ == "__main__":
    unittest.main()
