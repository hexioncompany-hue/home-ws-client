import asyncio
from dataclasses import dataclass, field
from typing import Any, List, Optional


@dataclass
class AppState:
    ws: Optional[Any] = None
    vps_connected: bool = False
    pc_online: bool = False
    reconnect_event: asyncio.Event = field(default_factory=asyncio.Event)
    apps: List[str] = field(
        default_factory=lambda: [
            "steam",
            "discord",
            "spotify",
            "chrome",
            "vscode",
            "notepad",
        ]
    )
