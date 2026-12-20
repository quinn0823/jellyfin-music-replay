import io
import unittest
from contextlib import redirect_stderr

from jellyfin_music_replay.matching import resolve_periods
from jellyfin_music_replay.periods import Period


class ResolvePeriodsTests(unittest.TestCase):
    def test_records_matched_and_unmatched_indices(self) -> None:
        periods = [
            Period(
                period_type="all_time",
                key=(),
                name="All Time",
                items=["Matched A", "Missing", "Matched B"],
            )
        ]
        index = {
            "Matched A": {"id": "id-a"},
            "Matched B": {"id": "id-b"},
        }

        stderr = io.StringIO()
        with redirect_stderr(stderr):
            resolve_periods(periods, index)

        self.assertEqual(periods[0].resolved_ids, ["id-a", "id-b"])
        self.assertEqual(periods[0].unmatched_indices, [1])

    def test_warns_for_duplicate_unmatched_names_only_once(self) -> None:
        periods = [
            Period(
                period_type="all_time",
                key=(),
                name="All Time",
                items=["Missing", "Missing"],
            )
        ]

        stderr = io.StringIO()
        with redirect_stderr(stderr):
            resolve_periods(periods, {})

        self.assertEqual(periods[0].unmatched_indices, [0, 1])
        self.assertEqual(stderr.getvalue().count("No match"), 1)


if __name__ == "__main__":
    unittest.main()
