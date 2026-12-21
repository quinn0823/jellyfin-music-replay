from collections.abc import Sequence

from jellyfin_music_replay import __version__
from jellyfin_music_replay.args import parse_args
from jellyfin_music_replay.check import write_unmatched_tsv
from jellyfin_music_replay.client import JellyfinClient
from jellyfin_music_replay.config import get_device_id, load_config
from jellyfin_music_replay.database import get_audio_playbacks
from jellyfin_music_replay.matching import build_jellyfin_index, resolve_periods
from jellyfin_music_replay.periods import aggregate_by_periods

MEDIA_BROWSER_CLIENT = "Jellyfin Music Replay"
VERSION = __version__

def main(argv: Sequence[str] | None = None) -> None:
    args = parse_args(argv)
    config = load_config(
        include_period_configs=not args.check,
        config_path=args.config,
    )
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
    print(f"Authenticated as user {user_id}.")

    # Fetch all audio items and build lookup index
    audio_items = client.get_audio_items(user_id)
    print(f"Fetched {len(audio_items)} audio items from Jellyfin.")

    jellyfin_index = build_jellyfin_index(audio_items)

    # Read playback data
    playbacks = get_audio_playbacks(config.playback_reporting_db)
    print(f"Read {len(playbacks)} audio playback records from database.")

    # Aggregate into periods, resolve ItemNames to IDs, handle unmatched items if --check is specified
    periods = aggregate_by_periods(playbacks, config)
    if not periods:
        print("No playback records to process. Exiting.")
        return

    if not args.check:
        print(f"Generated {len(periods)} periods:")
        for p in periods:
            print(f"    {p.name}: {len(p.items)} items")

        resolve_periods(periods, jellyfin_index)
    else:
        resolve_periods(periods, jellyfin_index)

        print(f"Found {len(periods[0].unmatched_indices)} unmatched items.")
        if periods[0].unmatched_indices:
            output_path = write_unmatched_tsv(periods[0])
            if args.dry_run:
                print(f"[Dry run] Would write unmatched items to {output_path}")
            else:
                print(f"Wrote unmatched items to {output_path}")
        return

    # Fetch existing playlists
    existing_playlists = client.get_playlists(user_id)
    playlist_name_to_id = {p["Name"]: p["Id"] for p in existing_playlists}

    # Create or update playlists
    for period in periods:
        if not period.resolved_ids:
            print(f"Skipping: {period.name} (no matched items)")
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
            missing_count = len(period.unmatched_indices)
            missing_text = f", -{missing_count} items" if missing_count else ""
            if args.dry_run:
                print(
                    f"[Dry run] Would update playlist: {period.name} "
                    f"({len(period.resolved_ids)} items{missing_text})"
                )
            else:
                client.update_playlist(playlist_name_to_id[period.name], body)
                print(
                    f"Updated playlist: {period.name} "
                    f"({len(period.resolved_ids)} items{missing_text})"
                )
        else:
            missing_count = len(period.unmatched_indices)
            missing_text = f", -{missing_count} items" if missing_count else ""
            if args.dry_run:
                print(
                    f"[Dry run] Would create playlist: {period.name} "
                    f"({len(period.resolved_ids)} items{missing_text})"
                )
            else:
                client.create_playlist(body)
                print(
                    f"Created playlist: {period.name} "
                    f"({len(period.resolved_ids)} items{missing_text})"
                )
