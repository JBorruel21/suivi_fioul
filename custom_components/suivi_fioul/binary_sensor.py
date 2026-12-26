"""Capteur binaire pour l'intégration Suivi Fioul."""
from __future__ import annotations

from homeassistant.components.binary_sensor import (
    BinarySensorDeviceClass,
    BinarySensorEntity,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from . import SuiviFioulManager
from .const import DOMAIN


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Configure le capteur binaire de l'intégration."""
    manager: SuiviFioulManager = hass.data[DOMAIN][entry.entry_id]
    async_add_entities([FioulBruleurEnMarcheBinarySensor(manager, entry)])


class FioulBruleurEnMarcheBinarySensor(BinarySensorEntity):
    """Indique si le brûleur est en cours d'exécution."""

    _attr_has_entity_name = True
    _attr_translation_key = "bruleur_en_marche"
    _attr_device_class = BinarySensorDeviceClass.RUNNING

    def __init__(self, manager: SuiviFioulManager, entry: ConfigEntry) -> None:
        self.manager = manager
        self._attr_device_info = manager.device_info
        self._attr_unique_id = f"{entry.entry_id}_bruleur_en_marche"

    async def async_added_to_hass(self) -> None:
        """Enregistre le capteur auprès du gestionnaire."""
        await super().async_added_to_hass()
        self.manager.register_listener(self._handle_update)

    async def async_will_remove_from_hass(self) -> None:
        """Désenregistre le capteur."""
        self.manager.unregister_listener(self._handle_update)
        await super().async_will_remove_from_hass()

    @callback
    def _handle_update(self) -> None:
        """Met à jour l'état dans Home Assistant."""
        self.async_write_ha_state()

    @property
    def is_on(self) -> bool:
        """Retourne True si le brûleur est en marche."""
        return self.manager.is_burner_on

    @property
    def extra_state_attributes(self) -> dict[str, float | str]:
        """Expose le capteur source et le seuil en Watts."""
        return {
            "capteur_puissance": self.manager.source_entity,
            "seuil_watts": self.manager.power_threshold,
        }
