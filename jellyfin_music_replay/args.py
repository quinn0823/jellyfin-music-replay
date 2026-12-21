import argparse
from collections.abc import Sequence


def parse_args(argv: Sequence[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="jellyfin-music-replay",
        description="Generate music replay playlists for Jellyfin over various time periods.",
    )
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument(
        "-c",
        "--check",
        action="store_true",
        help="check all-time playback records against Jellyfin and export unmatched items to TSV",
    )
    parser.add_argument(
        "-e",
        "--config",
        help="specify an environment variable file to use",
    )
    mode.add_argument(
        "-n",
        "--dry-run",
        action="store_true",
        help="run through playlist preparation without submitting changes",
    )
    return parser.parse_args(argv)
