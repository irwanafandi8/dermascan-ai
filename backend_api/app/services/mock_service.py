"""Deterministic mock inference service using contract fixtures (API.md section 4)."""

from __future__ import annotations

import asyncio
import copy
import hashlib
import json
from pathlib import Path
from typing import Any

MOCK_FIXTURE_FILES = (
    "analyze_success_BCC.json",  # index 0 -> TINGGI
    "analyze_success_ACK.json",  # index 1 -> SEDANG
    "analyze_success_NEV.json",  # index 2 -> RENDAH
)


class MockInferenceService:
    """Serves deterministic fixture responses keyed by sha256(image_bytes) % 3."""

    def __init__(self, fixtures_dir: Path) -> None:
        self._responses: list[dict[str, Any]] = []
        for filename in MOCK_FIXTURE_FILES:
            path = fixtures_dir / filename
            if not path.is_file():
                raise FileNotFoundError(f"Mock fixture missing: {path}")
            self._responses.append(json.loads(path.read_text(encoding="utf-8")))

    async def analyze(
        self,
        raw_bytes: bytes,
        mock_delay_ms: int | None = None,
    ) -> dict[str, Any]:
        """Return deterministic fixture response without touching disk."""
        if mock_delay_ms is not None and mock_delay_ms > 0:
            clamped_ms = min(mock_delay_ms, 60_000)
            await asyncio.sleep(clamped_ms / 1000.0)

        idx = int(hashlib.sha256(raw_bytes).hexdigest(), 16) % len(self._responses)
        payload = copy.deepcopy(self._responses[idx])
        if mock_delay_ms is not None and mock_delay_ms > 0:
            payload["inference_time_ms"] = int(min(mock_delay_ms, 60_000))
        return payload
