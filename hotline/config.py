"""Runtime settings. One object, read once, overridable by environment.

Kept deliberately small: the demo has no secret rotation, no multi-tenant
config and no remote services, so a dataclass plus a cache is enough.
"""

from __future__ import annotations

import os
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

from . import __version__

ROOT = Path(__file__).resolve().parent.parent


def _env(name: str, default: str) -> str:
    value = os.environ.get(name, "").strip()
    return value or default


@dataclass(frozen=True, slots=True)
class Settings:
    root: Path = ROOT
    db_path: Path = ROOT / ".hotline" / "hotline.db"
    fixture_dir: Path = ROOT / "fixtures" / "gopher"
    templates_dir: Path = ROOT / "hotline" / "templates"
    static_dir: Path = ROOT / "hotline" / "static"
    demo_email: str = "ghost@hotline.local"
    demo_display_name: str = "The Night Operator"
    token_secret: str = "dead-protocol-hotline-demo"
    version: str = __version__

    @property
    def db_url(self) -> str:
        return f"sqlite:///{self.db_path.as_posix()}"

    def ensure_dirs(self) -> None:
        self.db_path.parent.mkdir(parents=True, exist_ok=True)


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings(
        db_path=Path(_env("HOTLINE_DB_PATH", str(ROOT / ".hotline" / "hotline.db"))),
        fixture_dir=Path(_env("HOTLINE_FIXTURE_DIR", str(ROOT / "fixtures" / "gopher"))),
        demo_email=_env("HOTLINE_DEMO_EMAIL", "ghost@hotline.local"),
        demo_display_name=_env("HOTLINE_DEMO_NAME", "The Night Operator"),
        token_secret=_env("HOTLINE_TOKEN_SECRET", "dead-protocol-hotline-demo"),
    )
