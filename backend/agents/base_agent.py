from __future__ import annotations

import asyncio
import logging
from abc import ABC, abstractmethod
from datetime import datetime, timezone
from typing import Any

from backend.orchestrator.state import TransportState

logger = logging.getLogger(__name__)

MAX_RETRIES = 3
RETRY_DELAY_S = 1.0


class BaseAgent(ABC):
    name: str = "BaseAgent"
    layer: int = 0

    def __init__(self) -> None:
        self._log = logging.getLogger(f"agent.{self.name}")

    # ------------------------------------------------------------------
    # Public interface
    # ------------------------------------------------------------------

    async def run(self, state: TransportState) -> dict[str, Any]:
        """LangGraph node entry-point. Returns partial state dict."""
        self._log.info("Starting")
        status_patch = self._patch_status("running")

        try:
            result = await self._run_with_retry(state)
            status_patch = self._patch_status("done")
            self._log.info("Done")
            return {**result, **status_patch}
        except Exception as exc:  # noqa: BLE001
            self._log.error("Failed: %s", exc)
            status_patch = self._patch_status("error", str(exc))
            return status_patch

    # ------------------------------------------------------------------
    # Abstract
    # ------------------------------------------------------------------

    @abstractmethod
    async def _execute(self, state: TransportState) -> dict[str, Any]:
        """Override in each concrete agent. Return partial state dict."""

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------

    async def _run_with_retry(self, state: TransportState) -> dict[str, Any]:
        last_exc: Exception | None = None
        for attempt in range(1, MAX_RETRIES + 1):
            try:
                return await self._execute(state)
            except Exception as exc:  # noqa: BLE001
                last_exc = exc
                if attempt < MAX_RETRIES:
                    self._log.warning("Attempt %d/%d failed: %s", attempt, MAX_RETRIES, exc)
                    await asyncio.sleep(RETRY_DELAY_S * attempt)
        raise last_exc  # type: ignore[misc]

    def _patch_status(self, status: str, error: str | None = None) -> dict[str, Any]:
        entry = {
            "agent": self.name,
            "layer": self.layer,
            "status": status,
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }
        if error:
            entry["error"] = error
        event_entry = {
            "ts": datetime.now(timezone.utc).isoformat(),
            "agent": self.name,
            "layer": self.layer,
            "message": f"{self.name} → {status}" + (f": {error}" if error else ""),
            "level": "error" if status == "error" else "info",
        }
        return {
            "agent_statuses": [entry],
            "event_log": [event_entry],
        }

    @staticmethod
    def _now() -> str:
        return datetime.now(timezone.utc).isoformat()
