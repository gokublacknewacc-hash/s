from app.core.keys import normalize_key_name, key_name_to_vk, vk_to_key_name

def test_space_aliases():
    assert normalize_key_name("space") == "SPACE"
    assert normalize_key_name("Spacebar") == "SPACE"
    assert key_name_to_vk("SPACE") == 0x20
    assert vk_to_key_name(0x20) == "SPACE"

def test_letters_and_function_keys():
    assert key_name_to_vk("A") == 0x41
    assert key_name_to_vk("F5") == 0x74
