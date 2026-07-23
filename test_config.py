from app.core.models import AppConfig
from app.config.manager import ConfigManager

def test_config_roundtrip(tmp_path, monkeypatch):
    monkeypatch.setenv("APPDATA", str(tmp_path))
    m=ConfigManager("TestKeyFX")
    c=AppConfig()
    c.neostrafe.activation_key="SPACE"
    m.save(c)
    loaded=m.load()
    assert loaded.neostrafe.activation_key=="SPACE"
