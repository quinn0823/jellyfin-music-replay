import argparse
from collections.abc import Sequence


def parse_args(argv: Sequence[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="jellyfin-music-replay",
        description="Generate music replay playlists for Jellyfin over various time periods.",
    )
    parser.add_argument(
        "-n",
        "--dry-run",
        action="store_true",
        help="run through playlist preparation without submitting changes",
    )
    return parser.parse_args(argv)
