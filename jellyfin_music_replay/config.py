import os
import uuid
from dataclasses import dataclass

from dotenv import load_dotenv
from platformdirs import user_data_path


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


def _env(key: str, default: str = "") -> str:
    return os.environ.get(key, "").strip() or default


def _env_bool(key: str, default: bool = False) -> bool:
    value = os.environ.get(key, "").strip().lower()
    if not value:
        return default
    return value in ("true", "1", "yes")


def _env_int(key: str, default: int = 0) -> int:
    value = os.environ.get(key, "").strip()
    if not value:
        return default
    return int(value)


def _load_period_config(
    prefix: str,
    enabled_default: bool,
    limit_default: int,
    template_default: str,
    include_month_format: bool = False,
) -> PeriodConfig:
    return PeriodConfig(
        enabled=_env_bool(f"{prefix}_REPLAY", enabled_default),
        limit=_env_int(f"{prefix}_REPLAY_LIMIT", limit_default),
        year_format=_env(f"{prefix}_REPLAY_YEAR_FORMAT", "%Y"),
        title_template=_env(f"{prefix}_REPLAY_TITLE_TEMPLATE", template_default),
        month_format=_env(f"{prefix}_REPLAY_MONTH_FORMAT", "%m") if include_month_format else "%m",
    )


def get_device_id() -> str:
    device_id_path = user_data_path("jellyfin-music-replay") / "device_id"
    if device_id_path.exists() and device_id_path.read_text().strip():
        return device_id_path.read_text().strip()
    device_id_path.parent.mkdir(parents=True, exist_ok=True)
    new_id = uuid.uuid4().hex
    device_id_path.write_text(new_id)
    return new_id


def load_config(*, include_period_configs: bool = True) -> Config:
    load_dotenv()

    if include_period_configs:
        all_time = _load_period_config("ALL_TIME", True, 100, "Replay All Time")
        year = _load_period_config("YEAR", True, 100, "Replay {year}")
        half = _load_period_config("HALF", False, 75, "Replay {year} H{half}")
        quarter = _load_period_config("QUARTER", False, 50, "Replay {year} Q{quarter}")
        month = _load_period_config("MONTH", False, 25, "Replay {year} M{month}", include_month_format=True)
    else:
        all_time = PeriodConfig(True, 0, "%Y", "")
        year = half = quarter = month = PeriodConfig(False, 0, "%Y", "")

    return Config(
        device=_env("DEVICE", "Python"),
        url=_env("JELLYFIN_URL"),
        username=_env("JELLYFIN_USERNAME"),
        password=_env("JELLYFIN_PASSWORD"),
        playback_reporting_db=_env("PLAYBACK_REPORTING_DB"),
        is_public=_env_bool("IS_PUBLIC"),
        all_time=all_time,
        year=year,
        half=half,
        quarter=quarter,
        month=month,
    )
