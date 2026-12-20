# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added

- Support all-time and monthly replay playlists, including configurable limits, title templates, and `strftime` month formatting.
- Add `-n`, `--dry-run` option to prepare playlists without submitting changes to Jellyfin.
- Add `-c`, `--check` option to identify unmatched playback records and export them to `unmatched_items.tsv`.

### Changed

- Standardize Jellyfin connection environment variables as `JELLYFIN_URL`, `JELLYFIN_USERNAME`, and `JELLYFIN_PASSWORD`.
- Treat replay limits of `0` as unlimited.
- Update replay defaults: all-time and year replays are enabled with limits of 100; half-year, quarter, and month replays are disabled with limits of 75, 50, and 25 respectively.
- Retrieve the client version from the package metadata, instead of hardcoding it in the source code.
- Improve package metadata, and lower the minimum supported Python version from 3.14 to 3.10.
- Expand setup, configuration, and compatibility documentation.

### Fixed

- Load Jellyfin configuration variables correctly without overriding values already present in the process environment.
- Avoid formatting unsupported period types.

## [0.3.0] - 2026-12-16

### Added

- Include the number of unmatched tracks in playlist creation and update logs.

### Changed

- Match playback records to Jellyfin audio items through an `ItemName` lookup index, preferring the lower disc and track numbers when keys are duplicated.

## [0.2.0] - 2026-12-15

### Added

- Add pip installation support through `requirements.txt`.

### Changed

- Rename period enablement variables from `IS_*_REPLAY_DISABLED` to `*_REPLAY`; `true` now enables generation.
- Update setup, compatibility, and configuration documentation.

## [0.1.0] - 2026-06-02

### Added

- Generate year, half-year, and quarter replay playlists from Jellyfin Playback Reporting history, ranking tracks by total play duration.
- Configure per-period playlist limits, title templates, year formats, and playlist visibility.
- Authenticate with Jellyfin using a username and password, then create or update playlists.
- Support Windows environments where `USERNAME` is already set.
- Support non-Latin characters in the Jellyfin device name.
