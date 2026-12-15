import sys

from jellyfin_music_replay.client import JellyfinClient
from jellyfin_music_replay.config import get_device_id, load_config
from jellyfin_music_replay.database import get_audio_playbacks
from jellyfin_music_replay.periods import aggregate_by_periods

MEDIA_BROWSER_CLIENT = "Jellyfin Music Replay"
VERSION = "0.1.0"


def _build_jellyfin_index(audio_items: list[dict]) -> dict[str, dict]:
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


def _item_priority(item: dict) -> tuple[float, float]:
    parent_index_number = item["parent_index_number"]
    index_number = item["index_number"]
    return (
        parent_index_number if isinstance(parent_index_number, int) else float("inf"),
        index_number if isinstance(index_number, int) else float("inf"),
    )


def main() -> None:
    config = load_config()
    device_id = get_device_id()

    # Authenticate with Jellyfin
    client = JellyfinClient(config.url)
    _, user_id = client.authenticate(
        config.username,
        config.password,
        MEDIA_BROWSER_CLIENT,
        config.device,
        device_id,
        VERSION,
    )
    print(f"Authenticated as user {user_id}")

    # Fetch all audio items and build lookup index
    audio_items = client.get_audio_items(user_id)
    print(f"Fetched {len(audio_items)} audio items from Jellyfin")
    jellyfin_index = _build_jellyfin_index(audio_items)

    # Read playback data and aggregate into periods
    playbacks = get_audio_playbacks(config.playback_reporting_db)
    print(f"Read {len(playbacks)} audio playback records from database")

    periods = aggregate_by_periods(playbacks, config)
    print(f"Generated {len(periods)} period(s)")
    for p in periods:
        print(f"  {p.name}: {len(p.items)} items")

    if not periods:
        print("No periods to process. Exiting.")
        return

    # Resolve ItemNames to IDs
    warned_item_names: set[str] = set()
    for period in periods:
        resolved_ids = []
        for item_name in period.items:
            if item_name in jellyfin_index:
                resolved_ids.append(jellyfin_index[item_name]["id"])
            else:
                if item_name not in warned_item_names:
                    print(f"WARNING: No match for '{item_name}'", file=sys.stderr)
                    warned_item_names.add(item_name)
        period.resolved_ids = resolved_ids

    # Fetch existing playlists
    existing_playlists = client.get_playlists(user_id)
    playlist_name_to_id = {p["Name"]: p["Id"] for p in existing_playlists}

    # Create or update playlists
    for period in periods:
        if not period.resolved_ids:
            print(f"Skipping '{period.name}' (no matched items)")
            continue

        body = {
            "Name": period.name,
            "Ids": period.resolved_ids,
            "UserId": user_id,
            "MediaType": "Audio",
            "Users": [],
            "IsPublic": config.is_public,
        }

        if period.name in playlist_name_to_id:
            client.update_playlist(playlist_name_to_id[period.name], body)
            print(f"Updated playlist: {period.name} ({len(period.resolved_ids)} items)")
        else:
            client.create_playlist(body)
            print(f"Created playlist: {period.name} ({len(period.resolved_ids)} items)")
