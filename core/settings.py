"""JSON settings loader with safe defaults and atomic writes."""

import json
from pathlib import Path
from config import DEFAULT_SETTINGS, SETTINGS_PATH


class Settings:
    def __init__(self, path=SETTINGS_PATH):
        self.path = Path(path)
        self.data = json.loads(json.dumps(DEFAULT_SETTINGS))
        self.load()

    def load(self):
        if self.path.exists():
            try:
                loaded = json.loads(self.path.read_text(encoding="utf-8"))
                self._merge(self.data, loaded)
            except (OSError, json.JSONDecodeError) as exc:
                print(f"Settings file could not be read; defaults loaded: {exc}")
        else:
            self.save()
        return self.data

    @staticmethod
    def _merge(default, loaded):
        for key, value in loaded.items():
            if (
                key in default
                and isinstance(default[key], dict)
                and isinstance(value, dict)
            ):
                Settings._merge(default[key], value)
            elif key in default:
                default[key] = value

    def save(self):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        temp = self.path.with_suffix(".tmp")
        temp.write_text(json.dumps(self.data, indent=2), encoding="utf-8")
        temp.replace(self.path)
