# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

Jellyfin Music Replay — Generate music replay playlists for Jellyfin (like Spotify Wrapped / Apple Music Replay).

Reads playback history from a SQLite database (Playback Reporting plugin), ranks songs by total play duration for all time and per period (year/half/quarter/month), then creates/updates playlists in Jellyfin via its REST API.

The full specification and workflow details are in `README_CLAUDE.md` (Chinese). Read that file first for any implementation work.

## Development Commands

```bash
# Install dependencies (uv)
uv sync

# Run the tool
uv run python -m jellyfin_music_replay
```

## Architecture

### Module Structure

```
jellyfin_music_replay/
    __init__.py          # __version__
    __main__.py          # Entry point: python -m jellyfin_music_replay
    config.py            # Env vars, .device_id, dataclasses
    database.py          # SQLite reads (raw rows, no aggregation)
    client.py            # Jellyfin REST API (requests.Session)
    matching.py          # Jellyfin ItemName index and playback ID matching
    periods.py           # Period definition, aggregation, playlist name generation
    main.py              # Pipeline orchestration
```

### Data Flow

```
Jellyfin API (Audio items)
  -> Build ItemName index from AlbumArtists, Name, and Album
SQLite DB (PlaybackActivity table)
  -> Aggregate by period
  -> Resolve each ItemName against the index
  -> Generate ranked playlists per period
  -> Create/update playlists in Jellyfin via API
```

### Key Design Decisions

- **ItemName, not ItemId**: Songs are matched by the exact `ItemName` from the playback DB (format: `{AlbumArtists} - {Name} ({Album})`), using Jellyfin's `AlbumArtists`, `Name`, and `Album` fields to build the lookup index.
- **Lookup index by `ItemName`**: Built once from all Jellyfin Audio items using `AlbumArtists`, `Name`, and `Album`, then used to resolve playback records to their `Id`.
- **Duplicate lookup keys**: Prefer the item with the lower disc number (`ParentIndexNumber`), then the lower track number (`IndexNumber`).
- **Play duration, not play count**: Ranking is by total `PlayDuration` (seconds), not number of plays.
- **Parallel period statistics**: Each `Period` keeps `items`, `total_durations`, and `total_counts` aligned by index; durations and counts summarize the ranked item for that period. `resolve_periods()` records unmatched ranking indices in `unmatched_indices`.
- **Username/password auth** (not API key): API key-based auth can't update/delete playlists, so the app authenticates by username/password to obtain an access token.
- **`database.py` returns raw rows, `periods.py` does aggregation**: Clean separation — DB layer is unaware of period logic, period logic is unaware of DB.

### API Auth Headers

All Jellyfin API requests need:

```
Authorization: MediaBrowser Client="{MEDIA_BROWSER_CLIENT}", Device="{DEVICE}", DeviceId="{device_id}", Version="{VERSION}", Token="{access_token}"
```

### Environment Variables

See `.env.example` and `README_CLAUDE.md` for the full list. Key required vars:

- `JELLYFIN_URL` — Jellyfin URL
- `JELLYFIN_USERNAME`, `JELLYFIN_PASSWORD` — Jellyfin credentials
- `PLAYBACK_REPORTING_DB` — path to playback_reporting.db SQLite file

Optional vars control all-time and period generation, playlist limits, title templates, and year formatting per period type.

### Local State

- `.device_id` — random UUID stored in a text file at the project root (generated once, reused for subsequent runs)

### Project Structure

```
jellyfin_music_replay/          # Main package
samples/                        # Sample API responses for reference
specification/                  # Jellyfin OpenAPI spec

README_CLAUDE.md                # Full specification (read this first)
.env / .env.example             # Environment variables
pyproject.toml                  # Project config (uv, hatchling build backend)
.device_id                      # Persistent device UUID (gitignored)
```

## Key Notes

- `README_CLAUDE.md` is the authoritative specification — always read it before implementing
- The Jellyfin OpenAPI spec at `specification/jellyfin-openapi-10.10.7.json` is the API reference
- `samples/` contains real API response samples referenced by the spec
- User-facing output (playlist names, UI text) must be in English despite the spec being in Chinese
- Dependencies: `requests` (HTTP client), `python-dotenv` (`.env` loading) — all else is stdlib
