from typing import Tuple
import flet as ft

DEFAULT_VPS_URL = "wss://your-domain.com/ws/client"


def load_credentials(page: ft.Page) -> Tuple[str, str]:
    vps_url = page.client_storage.get("vps_url") or DEFAULT_VPS_URL
    token = page.client_storage.get("auth_token") or ""
    return vps_url, token


def save_credentials(page: ft.Page, vps_url: str, token: str) -> None:
    page.client_storage.set("vps_url", vps_url.strip())
    page.client_storage.set("auth_token", token.strip())
