import json
import os
from pathlib import Path
from typing import Optional, Tuple


def _get_storage_file() -> Path:
    base_dir = (
        os.environ.get("FLET_APP_STORAGE_DATA")
        or os.environ.get("FLET_APP_STORAGE_TEMP")
        or os.path.expanduser("~")
    )
    path = Path(base_dir)
    path.mkdir(parents=True, exist_ok=True)
    return path / "credentials.json"


def load_credentials(page=None) -> Tuple[str, str]:
    file_path = _get_storage_file()
    if not file_path.exists():
        return "", ""
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        if not isinstance(data, dict):
            return "", ""
        vps_url = str(data.get("vps_url") or "")
        token = str(data.get("token") or "")
        return vps_url, token
    except Exception:
        return "", ""


def save_credentials(
    page=None,
    vps_url: Optional[str] = "",
    token: Optional[str] = "",
) -> None:
    file_path = _get_storage_file()
    payload = {
        "vps_url": (vps_url or "").strip(),
        "token": (token or "").strip(),
    }
    try:
        with open(file_path, "w", encoding="utf-8") as f:
            json.dump(payload, f, ensure_ascii=False, indent=2)
    except Exception:
        pass
