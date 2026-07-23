from __future__ import annotations
import threading
from app.core.keys import normalize_key_name
from app.input.manager import InputManager

class SuperGlideController:
    def __init__(self, input_manager: InputManager):
        self.input = input_manager
        self.enabled = False
        self.activation_key = "SPACE"
        self.j_key = "J"
        self.c_key = "C"
        self.timing_ms = 30
        self.repeat_count = 1
        self.cooldown_ms = 500
        self._last = 0.0
        self._lock = threading.Lock()

    def configure(self, settings):
        self.enabled = settings.enabled
        self.activation_key = normalize_key_name(settings.activation_key)
        self.j_key = normalize_key_name(settings.j_key)
        self.c_key = normalize_key_name(settings.c_key)
        self.timing_ms = settings.timing_ms
        self.repeat_count = settings.repeat_count
        self.cooldown_ms = settings.cooldown_ms

    def on_key_pressed(self, key):
        import time
        if not self.enabled or normalize_key_name(key) != self.activation_key:
            return
        now = time.monotonic()
        with self._lock:
            if now - self._last < self.cooldown_ms / 1000:
                return
            self._last = now
        threading.Thread(target=self._run, name="SuperGlide", daemon=False).start()

    def _run(self):
        import time
        for _ in range(self.repeat_count):
            self.input.key_down(self.j_key, "superglide")
            time.sleep(self.timing_ms / 1000)
            self.input.key_up(self.j_key, "superglide")
            self.input.key_down(self.c_key, "superglide")
            time.sleep(self.timing_ms / 1000)
            self.input.key_up(self.c_key, "superglide")
        self.input.release_owner("superglide")

    def stop(self):
        self.input.release_owner("superglide")
