import os
import uuid
from dataclasses import dataclass
from pathlib import Path
from collections.abc import Mapping

from dotenv import dotenv_values
from platformdirs import user_config_path, user_data_path


CONFIG_TEMPLATE = """# DEVICE=Python

JELLYFIN_URL=http://localhost:8096
JELLYFIN_USERNAME=
JELLYFIN_PASSWORD=

PLAYBACK_REPORTING_DB=C:\\ProgramData\\Jellyfin\\Server\\data\\playback_reporting.db

# IS_PUBLIC=false

# ALL_TIME_REPLAY=true
# ALL_TIME_REPLAY_LIMIT=100
# ALL_TIME_REPLAY_TITLE_TEMPLATE=Replay All Time

# YEAR_REPLAY=true
# YEAR_REPLAY_LIMIT=100
# YEAR_REPLAY_YEAR_FORMAT=%Y
# YEAR_REPLAY_TITLE_TEMPLATE=Replay {year}

# HALF_REPLAY=false
# HALF_REPLAY_LIMIT=75
# HALF_REPLAY_YEAR_FORMAT=%Y
# HALF_REPLAY_TITLE_TEMPLATE=Replay {year} H{half}

# QUARTER_REPLAY=false
# QUARTER_REPLAY_LIMIT=50
# QUARTER_REPLAY_YEAR_FORMAT=%Y
# QUARTER_REPLAY_TITLE_TEMPLATE=Replay {year} Q{quarter}

# MONTH_REPLAY=false
# MONTH_REPLAY_LIMIT=25
# MONTH_REPLAY_YEAR_FORMAT=%Y
# MONTH_REPLAY_MONTH_FORMAT=%m
# MONTH_REPLAY_TITLE_TEMPLATE=Replay {year} M{month}
"""


@dataclass(frozen=True)
class PeriodConfig:
    enabled: bool
    limit: int
    year_format: str
    title_template: str
    month_format: str = "%m"


@dataclass(frozen=True)
class Config:
    device: str
    url: str
    username: str
    password: str
    playback_reporting_db: str
    is_public: bool
    all_time: PeriodConfig
    year: PeriodConfig
    half: PeriodConfig
    quarter: PeriodConfig
    month: PeriodConfig


def _env(env: Mapping[str, str | None], key: str, default: str = "") -> str:
    return (env.get(key) or "").strip() or default


def _env_bool(env: Mapping[str, str | None], key: str, default: bool = False) -> bool:
    value = (env.get(key) or "").strip().lower()
    if not value:
        return default
    return value in ("true", "1", "yes")


def _env_int(env: Mapping[str, str | None], key: str, default: int = 0) -> int:
    value = (env.get(key) or "").strip()
    if not value:
        return default
    return int(value)


def _load_period_config(
    env: Mapping[str, str | None],
    prefix: str,
    enabled_default: bool,
    limit_default: int,
    template_default: str,
    include_month_format: bool = False,
) -> PeriodConfig:
    return PeriodConfig(
        enabled=_env_bool(env, f"{prefix}_REPLAY", enabled_default),
        limit=_env_int(env, f"{prefix}_REPLAY_LIMIT", limit_default),
        year_format=_env(env, f"{prefix}_REPLAY_YEAR_FORMAT", "%Y"),
        title_template=_env(env, f"{prefix}_REPLAY_TITLE_TEMPLATE", template_default),
        month_format=_env(env, f"{prefix}_REPLAY_MONTH_FORMAT", "%m") if include_month_format else "%m",
    )


def _config_candidates(config_path: str | os.PathLike[str] | None) -> list[Path]:
    if config_path is not None:
        return [Path(config_path).expanduser()]
    return [
        Path.cwd() / "config.env",
        user_config_path("jellyfin-music-replay") / "config.env",
    ]


def _read_config(config_path: str | os.PathLike[str] | None) -> tuple[dict[str, str | None], Path | None]:
    if config_path is not None:
        candidate = Path(config_path).expanduser()
        if not candidate.is_file():
            candidate.parent.mkdir(parents=True, exist_ok=True)
            candidate.write_text(CONFIG_TEMPLATE, encoding="utf-8")
        try:
            return dict(dotenv_values(candidate)), candidate
        except OSError:
            return {}, candidate

    for candidate in _config_candidates(config_path):
        if candidate.is_file():
            try:
                return dict(dotenv_values(candidate)), candidate
            except OSError:
                continue
    return {}, None


def _missing_required_config(env: Mapping[str, str | None]) -> list[str]:
    required = ("JELLYFIN_URL", "JELLYFIN_USERNAME", "JELLYFIN_PASSWORD", "PLAYBACK_REPORTING_DB")
    return [key for key in required if not (env.get(key) or "").strip()]


def get_device_id() -> str:
    device_id_path = user_data_path("jellyfin-music-replay") / "device_id"
    if device_id_path.exists() and device_id_path.read_text().strip():
        return device_id_path.read_text().strip()
    device_id_path.parent.mkdir(parents=True, exist_ok=True)
    new_id = uuid.uuid4().hex
    device_id_path.write_text(new_id)
    return new_id


def load_config(
    *,
    include_period_configs: bool = True,
    config_path: str | os.PathLike[str] | None = None,
) -> Config:
    file_env, source_path = _read_config(config_path)
    env = dict(file_env)
    env.update({key: value for key, value in os.environ.items()})

    missing = _missing_required_config(env)
    if missing:
        if source_path is not None:
            destination = source_path
        else:
            destination = user_config_path("jellyfin-music-replay") / "config.env"
            destination.parent.mkdir(parents=True, exist_ok=True)
            if not destination.exists():
                destination.write_text(CONFIG_TEMPLATE, encoding="utf-8")
        print(
            f"Missing required environment variables: {', '.join(missing)}\n"
            f"Please edit the configuration file at {destination}."
        )
        raise SystemExit(1)

    if include_period_configs:
        all_time = _load_period_config(env, "ALL_TIME", True, 100, "Replay All Time")
        year = _load_period_config(env, "YEAR", True, 100, "Replay {year}")
        half = _load_period_config(env, "HALF", False, 75, "Replay {year} H{half}")
        quarter = _load_period_config(env, "QUARTER", False, 50, "Replay {year} Q{quarter}")
        month = _load_period_config(env, "MONTH", False, 25, "Replay {year} M{month}", include_month_format=True)
    else:
        all_time = PeriodConfig(True, 0, "%Y", "")
        year = half = quarter = month = PeriodConfig(False, 0, "%Y", "")

    return Config(
        device=_env(env, "DEVICE", "Python"),
        url=_env(env, "JELLYFIN_URL"),
        username=_env(env, "JELLYFIN_USERNAME"),
        password=_env(env, "JELLYFIN_PASSWORD"),
        playback_reporting_db=_env(env, "PLAYBACK_REPORTING_DB"),
        is_public=_env_bool(env, "IS_PUBLIC"),
        all_time=all_time,
        year=year,
        half=half,
        quarter=quarter,
        month=month,
    )
