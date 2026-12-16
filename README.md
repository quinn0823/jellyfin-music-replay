# Jellyfin Music Replay

Jellyfin Music Replay generates music replay playlists for Jellyfin, based on the [Playback Reporting](https://github.com/jellyfin/jellyfin-plugin-playbackreporting) plugin.

The tool reads your playback history from the Playback Reporting SQLite database, ranks songs by total play duration for all time and for each year / half-year / quarter / month, then creates or updates the corresponding playlists in Jellyfin.

## Prerequisites and Compatibility

- **[Jellyfin Server](https://jellyfin.org/)**: tested with `10.10.7`
- **[Playback Reporting](https://github.com/jellyfin/jellyfin-plugin-playbackreporting) plugin**: tested with `16.0.0.0`
- **[Python](https://www.python.org/)**: tested with `3.14`
- **[uv](https://docs.astral.sh/uv/)** (recommended) or pip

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
# Edit .env with your Jellyfin server URL, credentials, and database path
```

```bash
# Run
uv run -m jellyfin_music_replay
```

Or use the installed script:

```bash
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
# Edit .env with your Jellyfin Server URL, credentials, and database path
```

```bash
# Run
python -m jellyfin_music_replay
```

## Configuration

All settings are controlled via environment variables or a `.env` file in the project root.

### Required

| Variable                | Description                         | Example                                                     |
| ----------------------- | ----------------------------------- | ----------------------------------------------------------- |
| `URL`                   | Jellyfin Server URL                 | `http://localhost:8096`                                     |
| `USERNAME`              | Jellyfin username                   |
| `PASSWORD`              | Jellyfin password                   |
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
| `ALL_TIME_REPLAY_LIMIT`          | `100`                      | Max songs in the all-time replay                    |
| `ALL_TIME_REPLAY_TITLE_TEMPLATE` | `Replay All Time`          | All-time playlist name template                     |
|                                  |                            |                                                     |
| `YEAR_REPLAY`                    | `true`                     | Generate year replay playlists                      |
| `YEAR_REPLAY_LIMIT`              | `100`                      | Max songs per year replay                           |
| `YEAR_REPLAY_YEAR_FORMAT`        | `%Y`                       | Year format in year playlist name (`strftime`)      |
| `YEAR_REPLAY_TITLE_TEMPLATE`     | `Replay {year}`            | Year playlist name template                         |
|                                  |                            |                                                     |
| `HALF_REPLAY`                    | `false`                    | Generate half-year replay playlists                 |
| `HALF_REPLAY_LIMIT`              | `75`                       | Max songs per half-year replay                      |
| `HALF_REPLAY_YEAR_FORMAT`        | `%Y`                       | Year format in half-year playlist name (`strftime`) |
| `HALF_REPLAY_TITLE_TEMPLATE`     | `Replay {year} H{half}`    | Half-year playlist name template                    |
|                                  |                            |                                                     |
| `QUARTER_REPLAY`                 | `false`                    | Generate quarter replay playlists                   |
| `QUARTER_REPLAY_LIMIT`           | `50`                       | Max songs per quarter replay                        |
| `QUARTER_REPLAY_YEAR_FORMAT`     | `%Y`                       | Year format in quarter playlist name (`strftime`)   |
| `QUARTER_REPLAY_TITLE_TEMPLATE`  | `Replay {year} Q{quarter}` | Quarter playlist name template                      |
|                                  |                            |                                                     |
| `MONTH_REPLAY`                   | `false`                    | Generate month replay playlists                     |
| `MONTH_REPLAY_LIMIT`             | `25`                       | Max songs per month replay                          |
| `MONTH_REPLAY_YEAR_FORMAT`       | `%Y`                       | Year format in month playlist name (`strftime`)     |
| `MONTH_REPLAY_MONTH_FORMAT`      | `%m`                       | Month format in month playlist name (`strftime`)    |
| `MONTH_REPLAY_TITLE_TEMPLATE`    | `Replay {year} M{month}`   | Month playlist name template                        |

#### Template Placeholders

- `{year}`: formatted according to `*_YEAR_FORMAT` (`%Y`, or `%y`)
- `{half}`: `1` (Jan–Jun), `2` (Jul–Dec)
- `{quarter}`: `1` (Jan–Mar), `2` (Apr–Jun), `3` (Jul–Sep), `4` (Oct–Dec)
- `{month}`: formatted according to `MONTH_REPLAY_MONTH_FORMAT` (`%m`, `%b`, or `%B`)

#### Examples

| Config                                                                    | Resulting Playlist Names                                                                |
| ------------------------------------------------------------------------- | --------------------------------------------------------------------------------------- |
| Defaults                                                                  | `Replay All Time`, `Replay 2025`, `Replay 2025 H1`, `Replay 2025 Q1`, `Replay 2025 M01` |
| `HALF_REPLAY_TITLE_TEMPLATE='Replay {year}H{half}'`                       | `Replay 25H1`, `Replay 25H2`                                                            |
| `YEAR_REPLAY_YEAR_FORMAT='%y'`, `YEAR_REPLAY_TITLE_TEMPLATE='Top {year}'` | `Top 25`, `Top 26`                                                                      |

## Copyright

Licensed under the GNU General Public License v3.0.

Copyright © 2026 Jonathan Chiu
