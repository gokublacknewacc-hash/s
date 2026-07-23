from __future__ import annotations

import re
from typing import Optional

ALIASES = {
    "SPACEBAR": "SPACE",
    "RETURN": "ENTER",
    "ESCAPE": "ESC",
    "CONTROL": "CTRL",
    "PGUP": "PAGEUP",
    "PGDN": "PAGEDOWN",
    "DEL": "DELETE",
}

SPECIAL_VK = {
    "SPACE": 0x20, "ENTER": 0x0D, "ESC": 0x1B, "TAB": 0x09,
    "BACKSPACE": 0x08, "SHIFT": 0x10, "CTRL": 0x11, "ALT": 0x12,
    "LEFT": 0x25, "UP": 0x26, "RIGHT": 0x27, "DOWN": 0x28,
    "DELETE": 0x2E, "INSERT": 0x2D, "HOME": 0x24, "END": 0x23,
    "PAGEUP": 0x21, "PAGEDOWN": 0x22,
}

def normalize_key_name(name: str | None) -> str:
    value = (name or "").strip().upper()
    if not value:
        return ""
    return ALIASES.get(value, value)

def key_name_to_vk(name: str | None) -> Optional[int]:
    value = normalize_key_name(name)
    if value in SPECIAL_VK:
        return SPECIAL_VK[value]
    if len(value) == 1 and "A" <= value <= "Z":
        return ord(value)
    if len(value) == 1 and "0" <= value <= "9":
        return ord(value)
    m = re.fullmatch(r"F([1-9]|1[0-9]|2[0-4])", value)
    if m:
        return 0x70 + int(m.group(1)) - 1
    return None

def vk_to_key_name(vk: int) -> str:
    reverse = {v: k for k, v in SPECIAL_VK.items()}
    if vk in reverse:
        return reverse[vk]
    if 0x41 <= vk <= 0x5A:
        return chr(vk)
    if 0x30 <= vk <= 0x39:
        return chr(vk)
    if 0x70 <= vk <= 0x87:
        return f"F{vk - 0x70 + 1}"
    return f"VK_{vk:02X}"
