import asyncio
import json
from typing import Callable, Optional

import flet as ft
import websockets

from core.state import AppState
from core.storage import load_credentials


class WSService:
    def __init__(
        self,
        page: ft.Page,
        state: AppState,
        on_status_change: Callable[[], None],
        on_message: Callable[[dict], None],
        on_error: Callable[[str], None],
    ) -> None:
        self.page = page
        self.state = state
        self.on_status_change = on_status_change
        self.on_message = on_message
        self.on_error = on_error

    async def send_command(self, action: str, payload: Optional[dict] = None) -> None:
        ws = self.state.ws
        if not ws or not self.state.vps_connected:
            self.on_error("Нет подключения к VPS")
            return

        msg = {
            "type": "command",
            "action": action,
            "payload": payload or {},
        }
        try:
            await ws.send(json.dumps(msg))
        except Exception as exc:
            self.on_error(f"Ошибка отправки: {exc}")

    def trigger_reconnect(self) -> None:
        self.state.reconnect_event.set()

    async def run_loop(self) -> None:
        while True:
            self.state.reconnect_event.clear()
            vps_url, token = load_credentials(self.page)

            if not vps_url or not token:
                self.state.vps_connected = False
                self.state.pc_online = False
                self.on_status_change()
                await self.state.reconnect_event.wait()
                continue

            full_url = f"{vps_url}?token={token}"
            try:
                async with websockets.connect(
                    full_url,
                    ping_interval=20,
                    ping_timeout=20,
                    max_size=10 * 1024 * 1024,
                ) as ws:
                    self.state.ws = ws
                    self.state.vps_connected = True
                    self.on_status_change()

                    while not self.state.reconnect_event.is_set():
                        try:
                            raw = await asyncio.wait_for(ws.recv(), timeout=1.0)
                        except asyncio.TimeoutError:
                            continue

                        data = json.loads(raw)
                        if data.get("type") == "ping":
                            await ws.send(json.dumps({"type": "pong"}))
                        elif data.get("type") == "pong":
                            continue
                        else:
                            self.on_message(data)
            except Exception:
                pass
            finally:
                self.state.ws = None
                self.state.vps_connected = False
                self.state.pc_online = False
                self.on_status_change()

            if not self.state.reconnect_event.is_set():
                try:
                    await asyncio.wait_for(
                        self.state.reconnect_event.wait(), timeout=5.0
                    )
                except asyncio.TimeoutError:
                    pass
