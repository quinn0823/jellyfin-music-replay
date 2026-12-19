# Jellyfin Music Replay

Jellyfin Music Replay generates music replay playlists for Jellyfin, based on the [Playback Reporting](https://github.com/jellyfin/jellyfin-plugin-playbackreporting) plugin.

The tool reads your playback history from the Playback Reporting SQLite database, ranks songs by total play duration for all time and for each year / half-year / quarter / month, then creates or updates the corresponding playlists in Jellyfin.

## Prerequisites and Compatibility

- **[Jellyfin Server](https://jellyfin.org/)** with **[Playback Reporting](https://github.com/jellyfin/jellyfin-plugin-playbackreporting) plugin**
- **[Python](https://www.python.org/)** >= `3.10`
- **[uv](https://docs.astral.sh/uv/)** (recommended) or pip

The minimum compatible Jellyfin Server version is unknown. The following versions have been tested:

| Jellyfin Server | Playback Reporting Plugin | Compatible |
| --------------- | ------------------------- | ---------- |
| `10.10.7`       | `16.0.0.0`                | ✅         |
| `12.4`          | `19.0.0.0`                | ✅         |

## Quick Start

### uv

```bash
# Clone the repo
git clone https://github.com/quinn0823/jellyfin-music-replay.git
cd jellyfin-music-replay

# Install dependencies
uv sync

# Configure
cp .env.example .env
# Edit .env with your Jellyfin URL, credentials, and database path
```

```bash
# Run
uv run jellyfin-music-replay
```

### pip

```bash
# Clone the repo
git clone https://github.com/quinn0823/jellyfin-music-replay.git
cd jellyfin-music-replay

# Install dependencies
pip install -r requirements.txt

# Configure
cp .env.example .env
# Edit .env with your Jellyfin URL, credentials, and database path
```

```bash
# Run
python -m jellyfin_music_replay
```

## Modes

### Standard

Runs the complete workflow and submits playlist changes to Jellyfin:

```bash
uv run jellyfin-music-replay
# Or:
uv run -m jellyfin_music_replay
```

### Dry run

Runs through playlist preparation and prints whether each playlist would be created or updated, without submitting changes:

```bash
uv run jellyfin-music-replay -n
# Or:
uv run jellyfin-music-replay --dry-run
```

<!-- ### Check -->

## Configuration

All settings are controlled via environment variables or a `.env` file in the project root.

### Required

| Variable                | Description                         | Example                                                     |
| ----------------------- | ----------------------------------- | ----------------------------------------------------------- |
| `JELLYFIN_URL`                   | Jellyfin URL                 | `http://localhost:8096`                                     |
| `JELLYFIN_USERNAME`              | Jellyfin username                   |
| `JELLYFIN_PASSWORD`              | Jellyfin password                   |
| `PLAYBACK_REPORTING_DB` | Path to the `playback_reporting.db` | `C:\ProgramData\Jellyfin\Server\data\playback_reporting.db` |

### Optional

| Variable    | Default  | Description                                         |
| ----------- | -------- | --------------------------------------------------- |
| `DEVICE`    | `Python` | Device name shown in the Jellyfin dashboard         |
| `IS_PUBLIC` | `false`  | Whether generated playlists are publicly accessible |

### Playlist Controls

Each period type (all time, year, half-year, quarter, month) can be independently disabled and customized:

| Variable                         | Default                    | Description                                         |
| -------------------------------- | -------------------------- | --------------------------------------------------- |
| `ALL_TIME_REPLAY`                | `true`                     | Generate all-time replay playlists                  |
| `ALL_TIME_REPLAY_LIMIT`          | `100`                      | Max songs in the all-time replay (`0` = unlimited)  |
| `ALL_TIME_REPLAY_TITLE_TEMPLATE` | `Replay All Time`          | All-time playlist name template                     |
|                                  |                            |                                                     |
| `YEAR_REPLAY`                    | `true`                     | Generate year replay playlists                      |
| `YEAR_REPLAY_LIMIT`              | `100`                      | Max songs per year replay (`0` = unlimited)         |
| `YEAR_REPLAY_YEAR_FORMAT`        | `%Y`                       | Year format in year playlist name (`strftime`)      |
| `YEAR_REPLAY_TITLE_TEMPLATE`     | `Replay {year}`            | Year playlist name template                         |
|                                  |                            |                                                     |
| `HALF_REPLAY`                    | `false`                    | Generate half-year replay playlists                 |
| `HALF_REPLAY_LIMIT`              | `75`                       | Max songs per half-year replay (`0` = unlimited)    |
| `HALF_REPLAY_YEAR_FORMAT`        | `%Y`                       | Year format in half-year playlist name (`strftime`) |
| `HALF_REPLAY_TITLE_TEMPLATE`     | `Replay {year} H{half}`    | Half-year playlist name template                    |
|                                  |                            |                                                     |
| `QUARTER_REPLAY`                 | `false`                    | Generate quarter replay playlists                   |
| `QUARTER_REPLAY_LIMIT`           | `50`                       | Max songs per quarter replay (`0` = unlimited)      |
| `QUARTER_REPLAY_YEAR_FORMAT`     | `%Y`                       | Year format in quarter playlist name (`strftime`)   |
| `QUARTER_REPLAY_TITLE_TEMPLATE`  | `Replay {year} Q{quarter}` | Quarter playlist name template                      |
|                                  |                            |                                                     |
| `MONTH_REPLAY`                   | `false`                    | Generate month replay playlists                     |
| `MONTH_REPLAY_LIMIT`             | `25`                       | Max songs per month replay (`0` = unlimited)        |
| `MONTH_REPLAY_YEAR_FORMAT`       | `%Y`                       | Year format in month playlist name (`strftime`)     |
| `MONTH_REPLAY_MONTH_FORMAT`      | `%m`                       | Month format in month playlist name (`strftime`)    |
| `MONTH_REPLAY_TITLE_TEMPLATE`    | `Replay {year} M{month}`   | Month playlist name template                        |

#### Template Placeholders

- `{year}`: formatted according to `*_YEAR_FORMAT`
- `{half}`: `1` (Jan–Jun), `2` (Jul–Dec)
- `{quarter}`: `1` (Jan–Mar), `2` (Apr–Jun), `3` (Jul–Sep), `4` (Oct–Dec)
- `{month}`: formatted according to `MONTH_REPLAY_MONTH_FORMAT`

#### strftime Format Reference

[https://docs.python.org/3/library/datetime.html#strftime-and-strptime-format-codes](https://docs.python.org/3/library/datetime.html#strftime-and-strptime-format-codes)

- Year
    - `%Y`: 4-digit year (e.g., `2026`)
    - `%y`: 2-digit year (e.g., `26`)
- Month
    - `%m`: 2-digit month (`01`, `02`, …, `12`)
    - `%b`: abbreviated month name (`Jan`, `Feb`, …, `Dec`)
    - `%B`: full month name (`January`, `February`, …, `December`)

> [!NOTE]
> `%b` and `%B` are not recommended; cannot be sorted chronologically.

## Copyright

Licensed under the GNU General Public License v3.0.

Copyright © 2026 Jonathan Chiu
