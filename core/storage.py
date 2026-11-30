import json
import os
from pathlib import Path


def _get_storage_file() -> Path:
    base_dir = (
        os.environ.get("FLET_APP_STORAGE_DATA")
        or os.environ.get("FLET_APP_STORAGE_TEMP")
        or os.path.expanduser("~")
    )
    path = Path(base_dir)
    path.mkdir(parents=True, exist_ok=True)
    return path / "credentials.json"


def load_credentials(page=None) -> dict:
    file_path = _get_storage_file()
    if not file_path.exists():
        return {}
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            data = json.load(f)
            return data if isinstance(data, dict) else {}
    except Exception:
        return {}


def save_credentials(page=None, data: dict = None, **kwargs) -> None:
    file_path = _get_storage_file()
    payload = {}
    if isinstance(data, dict):
        payload.update(data)
    payload.update(kwargs)
    try:
        with open(file_path, "w", encoding="utf-8") as f:
            json.dump(payload, f, ensure_ascii=False, indent=2)
    except Exception:
        pass
