import sys

from jellyfin_music_replay.periods import Period


def build_jellyfin_index(audio_items: list[dict]) -> dict[str, dict]:
    jellyfin_index: dict[str, dict] = {}
    for item in audio_items:
        album_artists = ",".join(
            artist["Name"].strip()
            for artist in item.get("AlbumArtists", [])
            if artist.get("Name")
        )
        item_name = (
            f"{album_artists} - {(item.get('Name') or '').strip()} "
            f"({(item.get('Album') or '').strip()})"
        )
        entry = {
            "id": item["Id"],
            "index_number": item.get("IndexNumber"),
            "parent_index_number": item.get("ParentIndexNumber"),
        }

        current = jellyfin_index.get(item_name)
        if current is None or _item_priority(entry) < _item_priority(current):
            jellyfin_index[item_name] = entry

    return jellyfin_index


def resolve_periods(periods: list[Period], jellyfin_index: dict[str, dict]) -> None:
    warned_item_names: set[str] = set()
    for period in periods:
        resolved_ids: list[str] = []
        unmatched_indices: list[int] = []
        for index, item_name in enumerate(period.items):
            if item_name in jellyfin_index:
                resolved_ids.append(jellyfin_index[item_name]["id"])
            else:
                unmatched_indices.append(index)
                if item_name not in warned_item_names:
                    print(f"WARNING: No match for '{item_name}'", file=sys.stderr)
                    warned_item_names.add(item_name)
        period.resolved_ids = resolved_ids
        period.unmatched_indices = unmatched_indices


def _item_priority(item: dict) -> tuple[float, float]:
    parent_index_number = item["parent_index_number"]
    index_number = item["index_number"]
    return (
        parent_index_number if isinstance(parent_index_number, int) else float("inf"),
        index_number if isinstance(index_number, int) else float("inf"),
    )
