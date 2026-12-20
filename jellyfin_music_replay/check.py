import csv
import os
from pathlib import Path

from jellyfin_music_replay.periods import Period


UNMATCHED_TSV_FILENAME = "unmatched_items.tsv"


def write_unmatched_tsv(
    period: Period,
    directory: Path | str = Path.cwd(),
) -> Path:
    output_path = Path(os.path.join(directory, UNMATCHED_TSV_FILENAME))
    with output_path.open("w", newline="", encoding="utf-8") as tsv_file:
        writer = csv.writer(tsv_file, delimiter="\t")
        writer.writerow(["PlayTime", "PlayCount", "ItemName"])
        for index in period.unmatched_indices:
            writer.writerow([
                period.total_durations[index],
                period.total_counts[index],
                period.items[index],
            ])
    return output_path
