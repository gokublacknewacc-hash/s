from __future__ import annotations
from dataclasses import dataclass, asdict, field
from typing import Any

@dataclass
class NeoStrafeSettings:
    enabled: bool = False
    activation_key: str = "SPACE"
    interval_ms: int = 20
    target_key: str = "D"
    remap_enabled: bool = False

@dataclass
class SuperGlideSettings:
    enabled: bool = False
    activation_key: str = "SPACE"
    j_key: str = "J"
    c_key: str = "C"
    timing_ms: int = 30
    repeat_count: int = 1
    cooldown_ms: int = 500
    repeat_mode: str = "once"

@dataclass
class AppearanceSettings:
    theme: str = "dark"
    accent: str = "blue"
    ui_scale: float = 1.0
    animation_intensity: float = 1.0

@dataclass
class AppConfig:
    global_enabled: bool = True
    autostart: bool = False
    animations: bool = True
    sound: bool = False
    neostrafe: NeoStrafeSettings = field(default_factory=NeoStrafeSettings)
    superglide: SuperGlideSettings = field(default_factory=SuperGlideSettings)
    mappings: dict[str, str] = field(default_factory=dict)
    appearance: AppearanceSettings = field(default_factory=AppearanceSettings)
    active_profile: str = "Default"

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, raw: dict[str, Any]) -> "AppConfig":
        n = raw.get("neostrafe") or {}
        s = raw.get("superglide") or {}
        a = raw.get("appearance") or {}
        return cls(
            global_enabled=bool(raw.get("global_enabled", True)),
            autostart=bool(raw.get("autostart", False)),
            animations=bool(raw.get("animations", True)),
            sound=bool(raw.get("sound", False)),
            neostrafe=NeoStrafeSettings(
                enabled=bool(n.get("enabled", False)),
                activation_key=str(n.get("activation_key", "SPACE")),
                interval_ms=max(1, min(5000, int(n.get("interval_ms", 20)))),
                target_key=str(n.get("target_key", "D")),
                remap_enabled=bool(n.get("remap_enabled", False)),
            ),
            superglide=SuperGlideSettings(
                enabled=bool(s.get("enabled", False)),
                activation_key=str(s.get("activation_key", "SPACE")),
                j_key=str(s.get("j_key", "J")),
                c_key=str(s.get("c_key", "C")),
                timing_ms=max(1, min(5000, int(s.get("timing_ms", 30)))),
                repeat_count=max(1, min(100, int(s.get("repeat_count", 1)))),
                cooldown_ms=max(0, min(60000, int(s.get("cooldown_ms", 500)))),
                repeat_mode=str(s.get("repeat_mode", "once")),
            ),
            mappings={str(k).upper(): str(v).upper() for k, v in (raw.get("mappings") or {}).items()},
            appearance=AppearanceSettings(
                theme="dark",
                accent=str(a.get("accent", "blue")),
                ui_scale=max(0.75, min(1.5, float(a.get("ui_scale", 1.0)))),
                animation_intensity=max(0.0, min(2.0, float(a.get("animation_intensity", 1.0)))),
            ),
            active_profile=str(raw.get("active_profile", "Default")),
        )
