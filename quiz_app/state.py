from __future__ import annotations

from pathlib import Path
import json


DEFAULT_STATS = {"seen": 0, "missed": 0, "last_result": None, "hard_count": 0}


class ProgressStore:
    def __init__(self, path: Path) -> None:
        self.path = path
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self._data = self._load()

    def mark(self, qid: str, correct: bool, hard: bool = False) -> None:
        stats = self._data.setdefault("questions", {}).setdefault(qid, dict(DEFAULT_STATS))
        stats["seen"] += 1
        if not correct:
            stats["missed"] += 1
        if hard:
            stats["hard_count"] += 1
        stats["last_result"] = "correct" if correct else "wrong"
        self._save()

    def get_stats(self, qid: str) -> dict[str, int | str | None]:
        stats = self._data.setdefault("questions", {}).get(qid)
        if stats is None:
            return dict(DEFAULT_STATS)
        return dict(stats)

    def wrong_question_ids(self) -> set[str]:
        return {
            qid
            for qid, stats in self._data.get("questions", {}).items()
            if stats.get("last_result") == "wrong"
        }

    def hard_question_ids(self) -> set[str]:
        return {
            qid
            for qid, stats in self._data.get("questions", {}).items()
            if int(stats.get("hard_count", 0)) > 0 or int(stats.get("missed", 0)) >= 2
        }

    def _load(self) -> dict:
        if not self.path.exists():
            return {"questions": {}}
        return json.loads(self.path.read_text(encoding="utf-8"))

    def _save(self) -> None:
        self.path.write_text(
            json.dumps(self._data, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
