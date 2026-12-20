import csv
import tempfile
import unittest
from pathlib import Path

from jellyfin_music_replay.args import parse_args
from jellyfin_music_replay.check import write_unmatched_tsv
from jellyfin_music_replay.periods import Period


class CheckModeTests(unittest.TestCase):
    def test_dry_run_and_check_are_mutually_exclusive(self) -> None:
        with self.assertRaises(SystemExit):
            parse_args(["--dry-run", "--check"])

    def test_writes_unmatched_items_in_rank_order(self) -> None:
        period = Period(
            period_type="all_time",
            key=(),
            name="All Time",
            items=["Song A", "Song, B"],
            unmatched_indices=[1],
            total_durations=[20, 10],
            total_counts=[2, 1],
        )
        with tempfile.TemporaryDirectory() as directory:
            output_path = write_unmatched_tsv(period, Path(directory))
            with output_path.open(newline="", encoding="utf-8") as tsv_file:
                rows = list(csv.reader(tsv_file, delimiter="\t"))

        self.assertEqual(rows, [
            ["PlayTime", "PlayCount", "ItemName"],
            ["10", "1", "Song, B"],
        ])


if __name__ == "__main__":
    unittest.main()
