"""Remplacements minimaux pour les dépendances Home Assistant du code d'origine.

Le code de lanlink/ provient d'Aqara LANLink (absent42, MIT). Il importait
quelques classes de Home Assistant ; on les remplace ici par des équivalents
autonomes pour que la librairie fonctionne seule.
"""

from __future__ import annotations

from dataclasses import dataclass


class HomeAssistantError(Exception):
    """Erreur générique du hub (remplace homeassistant.exceptions.HomeAssistantError)."""


LANLinkError = HomeAssistantError


@dataclass(frozen=True)
class Effect:
    """Scène ou effet de lumière (copie de device/descriptors.Effect)."""

    name: str
    seq_id: str | None = None
    color_temp_kelvin: int | None = None
    brightness_pct: int | None = None


@dataclass(frozen=True)
class LightDescriptor:
    """Placeholder : la couche entités Home Assistant n'est pas reprise."""

    key: str = ""
    effects: tuple[Effect, ...] = ()
