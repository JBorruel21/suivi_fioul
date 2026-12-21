"""Boutons d'action pour valider un remplissage ou un plein complet."""
from __future__ import annotations

from homeassistant.components.button import ButtonEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from ... import SuiviFioulManager
from .const import DOMAIN


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Configure les boutons de remplissage."""
    manager: SuiviFioulManager = hass.data[DOMAIN][entry.entry_id]
    async_add_entities(
        [
            FioulValiderRemplissageButton(manager, entry),
            FioulCuvePleineButton(manager, entry),
        ]
    )


class FioulValiderRemplissageButton(ButtonEntity):
    """Bouton pour ajouter la quantité saisie au niveau de la cuve."""

    _attr_has_entity_name = True
    _attr_translation_key = "valider_remplissage"
    _attr_icon = "mdi:check-circle-outline"

    def __init__(self, manager: SuiviFioulManager, entry: ConfigEntry) -> None:
        self.manager = manager
        self._attr_unique_id = f"{entry.entry_id}_valider_remplissage"
        self._attr_device_info = manager.device_info

    async def async_press(self) -> None:
        """Exécute le remplissage partiel."""
        self.manager.apply_refill()


class FioulCuvePleineButton(ButtonEntity):
    """Bouton rapide pour déclarer la cuve pleine à 100 %."""

    _attr_has_entity_name = True
    _attr_translation_key = "cuve_pleine"
    _attr_icon = "mdi:gas-station"

    def __init__(self, manager: SuiviFioulManager, entry: ConfigEntry) -> None:
        self.manager = manager
        self._attr_unique_id = f"{entry.entry_id}_cuve_pleine"
        self._attr_device_info = manager.device_info

    async def async_press(self) -> None:
        """Remet le niveau de cuve au maximum."""
        self.manager.set_full_tank()
