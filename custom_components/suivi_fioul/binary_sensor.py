"""Capteurs binaires pour l'intégration Suivi Fioul."""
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
    """Configure les capteurs binaires de l'intégration."""
    manager: SuiviFioulManager = hass.data[DOMAIN][entry.entry_id]
    async_add_entities(
        [
            FioulBruleurEnMarcheBinarySensor(manager, entry),
            FioulBruleurAnomalieBinarySensor(manager, entry),
        ]
    )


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
        await super().async_added_to_hass()
        self.manager.register_listener(self._handle_update)

    async def async_will_remove_from_hass(self) -> None:
        self.manager.unregister_listener(self._handle_update)
        await super().async_will_remove_from_hass()

    @callback
    def _handle_update(self) -> None:
        self.async_write_ha_state()

    @property
    def is_on(self) -> bool:
        """Retourne True si le brûleur est en marche."""
        return self.manager.is_burner_on

    @property
    def extra_state_attributes(self) -> dict[str, float | str]:
        """Expose les paramètres de détection."""
        return {
            "capteur_puissance": self.manager.source_entity,
            "seuil_watts": self.manager.power_threshold,
            "pre_ventilation_s": self.manager.pre_heating_seconds,
            "post_ventilation_s": self.manager.post_ventilation_seconds,
            "intervalle_sonde_s": self.manager.scan_interval,
        }


class FioulBruleurAnomalieBinarySensor(BinarySensorEntity):
    """Indique une mise en sécurité potentielle (cycle anormalement court)."""

    _attr_has_entity_name = True
    _attr_translation_key = "anomalie_bruleur"
    _attr_device_class = BinarySensorDeviceClass.PROBLEM

    def __init__(self, manager: SuiviFioulManager, entry: ConfigEntry) -> None:
        self.manager = manager
        self._attr_device_info = manager.device_info
        self._attr_unique_id = f"{entry.entry_id}_anomalie_bruleur"

    async def async_added_to_hass(self) -> None:
        await super().async_added_to_hass()
        self.manager.register_listener(self._handle_update)

    async def async_will_remove_from_hass(self) -> None:
        self.manager.unregister_listener(self._handle_update)
        await super().async_will_remove_from_hass()

    @callback
    def _handle_update(self) -> None:
        self.async_write_ha_state()

    @property
    def is_on(self) -> bool:
        """Retourne True si le dernier cycle était inférieur au seuil d'alerte."""
        return self.manager.burner_fault

    @property
    def extra_state_attributes(self) -> dict[str, float]:
        """Expose la durée du dernier cycle et les seuils utilisés."""
        return {
            "duree_dernier_cycle_s": self.manager.last_cycle_duration,
            "seuil_alerte_configure_s": self.manager.min_cycle_seconds,
            "seuil_alerte_effectif_s": self.manager.effective_min_cycle_seconds,
            "incertitude_mesure_s": self.manager.scan_interval,
        }
