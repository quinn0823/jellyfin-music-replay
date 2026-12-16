# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added

- Generate an all-time replay playlist and monthly replay playlists.
    - Configure generation, track limits, and playlist title templates for the new replay modes.
    - Support `strftime` month formats in monthly replay titles through `MONTH_REPLAY_MONTH_FORMAT`.
- Add focused tests for all-time and monthly period aggregation.

### Changed

- Lower the minimum supported Python version to 3.10.
- Change the default replay limits to 100 for all-time, 100 for year, 75 for half-year, 50 for quarter, and 25 for month.
- Disable half-year, quarter, and monthly replay generation by default.
- Update setup and compatibility documentation, including the `strftime` format reference and tested Jellyfin Server 12.4 / Playback Reporting 19.0.0.0 versions.

### Fixed

- Raise a clear error for unsupported period types instead of attempting to format an unknown replay period.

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
