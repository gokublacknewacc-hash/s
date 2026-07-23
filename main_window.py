
from __future__ import annotations

import logging

from PySide6.QtWidgets import (
    QMainWindow,
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QPushButton,
    QLabel,
    QStackedWidget,
    QCheckBox,
    QSpinBox,
    QTabWidget,
    QMessageBox,
    QListWidget,
    QInputDialog,
)

from app.config.manager import ConfigManager
from app.profiles.manager import ProfileManager, ProfileError
from app.input.manager import InputManager
from app.input.hook import GlobalKeyboardHook
from app.features.neostrafe.worker import NeoStrafeController
from app.features.superglide.worker import SuperGlideController
from app.ui.rebind import RebindWidget
from app.notifications.toast import Toast


log = logging.getLogger(__name__)


class MainWindow(QMainWindow):
    def __init__(self, app):
        super().__init__()

        self.app = app

        self.config_manager = ConfigManager()
        self.config = self.config_manager.load()

        self.profiles = ProfileManager(self.config_manager.root)

        self.input = InputManager()
        self.hook = GlobalKeyboardHook(self)

        self.neo = NeoStrafeController(self.input)
        self.super = SuperGlideController(self.input)

        self._build()
        self._apply_config()

        self.hook.keyPressed.connect(self._key_down)
        self.hook.keyReleased.connect(self._key_up)
        self.hook.error.connect(
            lambda e: self.toast("Keyboard hook error: " + e, "error")
        )

        self.hook.start()

    def _build(self):
        self.setWindowTitle("KeyFX Remake")
        self.resize(1050, 700)

        root = QWidget()
        self.setCentralWidget(root)

        outer = QVBoxLayout(root)

        # Navigation bar
        nav = QHBoxLayout()

        self.pages = QStackedWidget()

        # IMPORTANT:
        # enumerate() gives each button its correct page index.
        for index, name in enumerate(
            ("HOME", "SETTINGS", "PROFILES", "ABOUT")
        ):
            button = QPushButton(name)

            # Capture the current index for this button.
            button.clicked.connect(
                lambda checked=False, i=index:
                self.pages.setCurrentIndex(i)
            )

            nav.addWidget(button)

        outer.addLayout(nav)
        outer.addWidget(self.pages)

        # Pages
        self._home()
        self._settings()
        self._profiles()
        self._about()

        # Emergency Stop
        self.emergency = QPushButton("EMERGENCY STOP")
        self.emergency.setObjectName("Emergency")
        self.emergency.clicked.connect(self.emergency_stop)

        outer.addWidget(self.emergency)

    def _home(self):
        w = QWidget()
        l = QVBoxLayout(w)

        self.neo_status = QLabel()
        self.super_status = QLabel()
        self.injected = QLabel()

        self.global_enable = QCheckBox("Global Enable")
        self.global_enable.toggled.connect(self._global_changed)

        l.addWidget(QLabel("<h1>KeyFX Remake</h1>"))
        l.addWidget(self.neo_status)
        l.addWidget(self.super_status)
        l.addWidget(self.injected)
        l.addWidget(self.global_enable)

        self.pages.addWidget(w)

    def _settings(self):
        w = QWidget()
        l = QVBoxLayout(w)

        tabs = QTabWidget()

        # General settings
        general = QWidget()
        gl = QVBoxLayout(general)

        self.auto = QCheckBox("Autostart")
        self.anim = QCheckBox("Animations")

        gl.addWidget(self.auto)
        gl.addWidget(self.anim)

        tabs.addTab(general, "GENERAL")

        # NeoStrafe settings
        neo = QWidget()
        nl = QVBoxLayout(neo)

        self.neo_enable = QCheckBox("Enable NeoStrafe")
        self.neo_key = RebindWidget("SPACE")
        self.neo_target = RebindWidget("D")

        self.neo_interval = QSpinBox()
        self.neo_interval.setRange(1, 5000)

        nl.addWidget(self.neo_enable)
        nl.addWidget(QLabel("Activation key"))
        nl.addWidget(self.neo_key)
        nl.addWidget(QLabel("Target key"))
        nl.addWidget(self.neo_target)
        nl.addWidget(QLabel("Interval (ms)"))
        nl.addWidget(self.neo_interval)

        tabs.addTab(neo, "NEOSTRAFE")

        # SuperGlide settings
        sup = QWidget()
        sl = QVBoxLayout(sup)

        self.sup_enable = QCheckBox("Enable SuperGlide")

        self.sup_key = RebindWidget("SPACE")
        self.sup_j = RebindWidget("J")
        self.sup_c = RebindWidget("C")

        self.sup_timing = QSpinBox()
        self.sup_timing.setRange(1, 5000)

        self.sup_repeat = QSpinBox()
        self.sup_repeat.setRange(1, 100)

        self.sup_cooldown = QSpinBox()
        self.sup_cooldown.setRange(0, 60000)

        sl.addWidget(self.sup_enable)

        for label, widget in [
            ("Activation key", self.sup_key),
            ("J key", self.sup_j),
            ("C key", self.sup_c),
            ("Timing (ms)", self.sup_timing),
            ("Repeat count", self.sup_repeat),
            ("Cooldown (ms)", self.sup_cooldown),
        ]:
            sl.addWidget(QLabel(label))
            sl.addWidget(widget)

        tabs.addTab(sup, "SUPERGLIDE")

        l.addWidget(tabs)

        save = QPushButton("Save Settings")
        save.clicked.connect(self.save_settings)

        l.addWidget(save)

        self.pages.addWidget(w)

    def _profiles(self):
        w = QWidget()
        l = QVBoxLayout(w)

        self.profile_list = QListWidget()
        l.addWidget(self.profile_list)

        row = QHBoxLayout()

        for text, fn in [
            ("Create", self.create_profile),
            ("Load", self.load_profile),
            ("Save", self.save_profile),
            ("Rename", self.rename_profile),
            ("Delete", self.delete_profile),
        ]:
            b = QPushButton(text)
            b.clicked.connect(fn)
            row.addWidget(b)

        l.addLayout(row)

        self.pages.addWidget(w)

        self.refresh_profiles()

    def _about(self):
        w = QWidget()
        l = QVBoxLayout(w)

        l.addWidget(
            QLabel(
                "<h2>KeyFX Remake</h2>"
                "<p>Windows input automation utility with safe key tracking.</p>"
            )
        )

        self.pages.addWidget(w)

    def _apply_config(self):
        c = self.config

        self.global_enable.setChecked(c.global_enabled)

        self.auto.setChecked(c.autostart)
        self.anim.setChecked(c.animations)

        self.neo_enable.setChecked(c.neostrafe.enabled)
        self.neo_key.edit.setText(c.neostrafe.activation_key)
        self.neo_target.edit.setText(c.neostrafe.target_key)
        self.neo_interval.setValue(c.neostrafe.interval_ms)

        self.sup_enable.setChecked(c.superglide.enabled)
        self.sup_key.edit.setText(c.superglide.activation_key)
        self.sup_j.edit.setText(c.superglide.j_key)
        self.sup_c.edit.setText(c.superglide.c_key)

        self.sup_timing.setValue(c.superglide.timing_ms)
        self.sup_repeat.setValue(c.superglide.repeat_count)
        self.sup_cooldown.setValue(c.superglide.cooldown_ms)

        self.neo.configure(c.neostrafe)
        self.super.configure(c.superglide)

        self.update_status()

    def save_settings(self):
        c = self.config

        c.global_enabled = self.global_enable.isChecked()

        c.autostart = self.auto.isChecked()
        c.animations = self.anim.isChecked()

        c.neostrafe.enabled = self.neo_enable.isChecked()
        c.neostrafe.activation_key = self.neo_key.value()
        c.neostrafe.target_key = self.neo_target.value()
        c.neostrafe.interval_ms = self.neo_interval.value()

        c.superglide.enabled = self.sup_enable.isChecked()
        c.superglide.activation_key = self.sup_key.value()
        c.superglide.j_key = self.sup_j.value()
        c.superglide.c_key = self.sup_c.value()

        c.superglide.timing_ms = self.sup_timing.value()
        c.superglide.repeat_count = self.sup_repeat.value()
        c.superglide.cooldown_ms = self.sup_cooldown.value()

        self.config_manager.save(c)

        self.neo.configure(c.neostrafe)
        self.super.configure(c.superglide)

        self.toast("Settings saved", "success")

        self.update_status()

    def _global_changed(self, checked):
        self.config.global_enabled = checked

        if not checked:
            self.emergency_stop()

    def _key_down(self, key):
        if not self.config.global_enabled:
            return

        self.neo.on_key_pressed(key)
        self.super.on_key_pressed(key)

    def _key_up(self, key):
        if not self.config.global_enabled:
            return

        self.neo.on_key_released(key)

    def emergency_stop(self):
        self.neo.stop()
        self.super.stop()
        self.input.emergency_stop()

        self.toast(
            "Emergency Stop activated",
            "warning"
        )

        self.update_status()

    def update_status(self):
        self.neo_status.setText(
            f"NeoStrafe: "
            f"{'ON' if self.neo.enabled else 'OFF'} | "
            f"Activation: {self.neo.activation_key}"
        )

        self.super_status.setText(
            f"SuperGlide: "
            f"{'ON' if self.super.enabled else 'OFF'} | "
            f"Activation: {self.super.activation_key}"
        )

        self.injected.setText(
            f"Injected keys: {self.input.injected_count}"
        )

    def toast(self, msg, kind="info"):
        Toast(self, msg, kind)

    def refresh_profiles(self):
        self.profile_list.clear()
        self.profile_list.addItems(
            self.profiles.list_profiles()
        )

    def selected_profile(self):
        item = self.profile_list.currentItem()

        return item.text() if item else None

    def create_profile(self):
        name, ok = QInputDialog.getText(
            self,
            "Create Profile",
            "Name:"
        )

        if ok and name:
            try:
                self.profiles.save(name, self.config)
                self.refresh_profiles()

            except Exception as e:
                QMessageBox.warning(
                    self,
                    "Error",
                    str(e)
                )

    def load_profile(self):
        name = self.selected_profile()

        if not name:
            return

        try:
            self.config = self.profiles.load(name)
            self.config.active_profile = name

            self.config_manager.save(self.config)

            self._apply_config()

            self.toast(
                f"Loaded {name}",
                "success"
            )

        except ProfileError as e:
            QMessageBox.warning(
                self,
                "Profile Error",
                str(e)
            )

    def save_profile(self):
        name = self.selected_profile() or "Default"

        try:
            self.profiles.save(
                name,
                self.config
            )

            self.toast(
                f"Saved {name}",
                "success"
            )

        except Exception as e:
            QMessageBox.warning(
                self,
                "Error",
                str(e)
            )

    def rename_profile(self):
        old = self.selected_profile()

        if not old:
            return

        new, ok = QInputDialog.getText(
            self,
            "Rename Profile",
            "New name:"
        )

        if ok and new:
            try:
                self.profiles.rename(
                    old,
                    new
                )

                self.refresh_profiles()

            except ProfileError as e:
                QMessageBox.warning(
                    self,
                    "Error",
                    str(e)
                )

    def delete_profile(self):
        name = self.selected_profile()

        if not name:
            return

        try:
            self.profiles.delete(name)
            self.refresh_profiles()

        except ProfileError as e:
            QMessageBox.warning(
                self,
                "Error",
                str(e)
            )

    def closeEvent(self, event):
        self.neo.stop()
        self.super.stop()

        self.input.emergency_stop()
        self.hook.stop()

        try:
            self.config_manager.save(
                self.config
            )

        except Exception:
            log.exception(
                "Failed to save configuration on shutdown"
            )

        event.accept()

