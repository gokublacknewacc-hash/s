from app.input.manager import InputManager

def test_injected_state_is_tracked_and_released():
    m=InputManager()
    assert m.key_down("SPACE","test")
    assert m.injected_count == 1
    assert m.key_up("SPACE","test")
    assert m.injected_count == 0

def test_emergency_stop():
    m=InputManager()
    m.key_down("A","x"); m.key_down("B","y")
    m.emergency_stop()
    assert m.injected_count == 0
