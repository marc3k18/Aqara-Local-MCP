"""Minimal stand-ins for the Home Assistant classes used by the original code.

The lanlink/ code comes from Aqara LANLink (absent42, MIT). It imported a few
Home Assistant classes; they are replaced here so the library runs on its own.
"""

from __future__ import annotations

from dataclasses import dataclass


class HomeAssistantError(Exception):
    """Generic hub error (replaces homeassistant.exceptions.HomeAssistantError)."""


LANLinkError = HomeAssistantError


@dataclass(frozen=True)
class Effect:
    """Light scene or effect (copy of device/descriptors.Effect)."""

    name: str
    seq_id: str | None = None
    color_temp_kelvin: int | None = None
    brightness_pct: int | None = None


@dataclass(frozen=True)
class LightDescriptor:
    """Placeholder: the Home Assistant entity layer is not included."""

    key: str = ""
    effects: tuple[Effect, ...] = ()
