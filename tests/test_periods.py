import unittest
from dataclasses import replace
from datetime import datetime

from jellyfin_music_replay.config import Config, PeriodConfig
from jellyfin_music_replay.periods import aggregate_by_periods


def _period_config(
    limit: int,
    title_template: str,
    enabled: bool = True,
    month_format: str = "%m",
) -> PeriodConfig:
    return PeriodConfig(
        enabled=enabled,
        limit=limit,
        year_format="%Y",
        title_template=title_template,
        month_format=month_format,
    )


class AggregatePeriodsTests(unittest.TestCase):
    def setUp(self) -> None:
        self.config = Config(
            device="Python",
            url="",
            username="",
            password="",
            playback_reporting_db="",
            is_public=False,
            all_time=_period_config(10, "All Time"),
            year=_period_config(100, "Year {year}", enabled=False),
            half=_period_config(50, "Half {year}-{half}", enabled=False),
            quarter=_period_config(25, "Quarter {year}-{quarter}", enabled=False),
            month=_period_config(10, "Month {year}-{month}"),
        )

    def test_all_time_combines_records_across_years_and_ranks_total_duration(self) -> None:
        playbacks = [
            ("Song A", "2024-12-31T23:59:00", 30),
            ("Song B", "2025-01-01T00:01:00", 50),
            ("Song A", "2025-02-01T00:00:00", 40),
        ]
        config = replace(
            self.config,
            month=_period_config(10, "Month {year}-{month}", enabled=False),
        )

        periods = aggregate_by_periods(playbacks, config)

        self.assertEqual(
            [(period.name, period.items) for period in periods],
            [("All Time", ["Song A", "Song B"])],
        )
        self.assertEqual(periods[0].total_durations, [70, 50])
        self.assertEqual(periods[0].total_counts, [2, 1])

    def test_monthly_periods_are_separated_and_zero_padded_by_default(self) -> None:
        playbacks = [
            ("Song A", "2025-01-31T23:59:00", 20),
            ("Song B", "2025-02-01T00:00:00", 30),
            ("Song C", "2026-01-01T00:00:00", 40),
        ]

        periods = aggregate_by_periods(playbacks, self.config)

        self.assertEqual(
            [(period.name, period.items) for period in periods],
            [
                ("All Time", ["Song C", "Song B", "Song A"]),
                ("Month 2025-01", ["Song A"]),
                ("Month 2025-02", ["Song B"]),
                ("Month 2026-01", ["Song C"]),
            ],
        )

    def test_all_time_and_monthly_can_be_disabled_independently(self) -> None:
        playbacks = [("Song A", "2025-01-01T00:00:00", 10)]
        all_time_disabled = replace(
            self.config,
            all_time=_period_config(10, "All Time", enabled=False),
        )
        month_disabled = replace(
            self.config,
            month=_period_config(10, "Month {year}-{month}", enabled=False),
        )

        self.assertEqual(
            [period.name for period in aggregate_by_periods(playbacks, all_time_disabled)],
            ["Month 2025-01"],
        )
        self.assertEqual(
            [period.name for period in aggregate_by_periods(playbacks, month_disabled)],
            ["All Time"],
        )

    def test_zero_limit_is_unlimited(self) -> None:
        playbacks = [
            ("Song A", "2025-01-01T00:00:00", 30),
            ("Song B", "2025-01-01T00:00:00", 20),
            ("Song C", "2025-01-01T00:00:00", 10),
        ]
        config = replace(
            self.config,
            all_time=_period_config(0, "All Time"),
            month=_period_config(10, "Month {year}-{month}", enabled=False),
        )

        periods = aggregate_by_periods(playbacks, config)

        self.assertEqual(periods[0].items, ["Song A", "Song B", "Song C"])

    def test_month_format_supports_strftime_directives(self) -> None:
        playbacks = [
            ("Song A", "2025-01-01T00:00:00", 10),
            ("Song B", "2025-02-01T00:00:00", 10),
        ]
        config = replace(
            self.config,
            month=_period_config(10, "Month {year} {month}", month_format="%B"),
        )

        periods = aggregate_by_periods(playbacks, config)

        self.assertEqual(
            [period.name for period in periods],
            [
                "All Time",
                f"Month 2025 {datetime(2025, 1, 1).strftime('%B')}",
                f"Month 2025 {datetime(2025, 2, 1).strftime('%B')}",
            ],
        )

if __name__ == "__main__":
    unittest.main()
