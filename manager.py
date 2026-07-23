from __future__ import annotations
import json, logging, os, tempfile
from pathlib import Path
from app.core.models import AppConfig

log = logging.getLogger(__name__)

class ConfigManager:
    def __init__(self, app_name="KeyFX_Remake"):
        root = Path(os.getenv("APPDATA") or Path.home() / ".config")
        self.root = root / app_name
        self.root.mkdir(parents=True, exist_ok=True)
        self.path = self.root / "config.json"

    def load(self) -> AppConfig:
        if not self.path.exists():
            cfg = AppConfig()
            self.save(cfg)
            return cfg
        try:
            raw = json.loads(self.path.read_text(encoding="utf-8"))
            if not isinstance(raw, dict):
                raise ValueError("configuration root must be an object")
            return AppConfig.from_dict(raw)
        except Exception:
            log.exception("Failed to load configuration; using defaults")
            return AppConfig()

    def save(self, config: AppConfig) -> None:
        payload = json.dumps(config.to_dict(), indent=2)
        fd, tmp = tempfile.mkstemp(prefix="config-", suffix=".tmp", dir=self.root)
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as f:
                f.write(payload)
                f.flush()
                os.fsync(f.fileno())
            os.replace(tmp, self.path)
        finally:
            if os.path.exists(tmp):
                os.unlink(tmp)
