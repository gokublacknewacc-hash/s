# KeyFX Remake

Fresh PySide6 Windows desktop application.

## Run

```bat
python -m pip install -r requirements.txt
python run.py
```

## Rebinding

Go to Settings -> NeoStrafe -> click **Rebind**. The control changes to **Press a key...**. Press Space (or another key). The captured key is normalized and saved as the activation key.

The application uses a Windows low-level keyboard hook to detect global key presses and Windows `SendInput` for injected keyboard events.

## Testing

```bat
pytest
```

The global keyboard hook and native `SendInput` path require Windows for full manual verification. Non-Windows test runs exercise key normalization and simulated input-state tracking only.

## Safety

Emergency Stop stops feature controllers and releases all keys tracked as injected. Application shutdown also stops workers, releases injected keys, stops the keyboard hook, and saves configuration.
