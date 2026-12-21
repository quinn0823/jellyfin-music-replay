import os
import uuid
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv
from platformdirs import user_config_path, user_data_path


EXAMPLE_CONFIG = """# DEVICE=Python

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

REQUIRED_ENVIRONMENT_VARIABLES = (
    "JELLYFIN_URL",
    "JELLYFIN_USERNAME",
    "JELLYFIN_PASSWORD",
    "PLAYBACK_REPORTING_DB",
)

PACKAGE_NAME = "jellyfin-music-replay"
DEFAULT_CONFIG_PATH = user_config_path(PACKAGE_NAME) / "config.env"
DEFAULT_DEVICE_ID_PATH = user_data_path(PACKAGE_NAME) / "device_id"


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
    device_id_path = DEFAULT_DEVICE_ID_PATH
    if device_id_path.exists() and device_id_path.read_text().strip():
        return device_id_path.read_text().strip()
    device_id_path.parent.mkdir(parents=True, exist_ok=True)
    new_id = uuid.uuid4().hex
    device_id_path.write_text(new_id)
    return new_id


def _write_example_config(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        return
    path.write_text(EXAMPLE_CONFIG, encoding="utf-8")
    if os.name == "posix":
        path.chmod(0o600)


def _missing_required_variables() -> list[str]:
    return [key for key in REQUIRED_ENVIRONMENT_VARIABLES if not os.environ.get(key, "").strip()]


def load_config(
    *,
    include_period_configs: bool = True,
    config_path: str | os.PathLike[str] | None = None,
) -> Config:
    if config_path is not None:
        selected_config = Path(config_path).expanduser()
        if not selected_config.exists():
            _write_example_config(selected_config)
            print("Specified configuration file does not exist. An example has been created.")
            print(f"Please update the configuration file at {selected_config} and run again.")
            raise SystemExit(0)
    else:
        current_directory_config = Path.cwd() / "config.env"
        if current_directory_config.exists():
            selected_config = current_directory_config
        elif DEFAULT_CONFIG_PATH.exists():
            selected_config = DEFAULT_CONFIG_PATH
        else:
            selected_config = DEFAULT_CONFIG_PATH
    load_dotenv(selected_config, override=False)

    missing = _missing_required_variables()
    if missing:
        _write_example_config(selected_config)
        print(f"Required environment variables are missing: {', '.join(missing)}")
        print(f"Please update the configuration file at {selected_config} and run again.")
        raise SystemExit(0)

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
