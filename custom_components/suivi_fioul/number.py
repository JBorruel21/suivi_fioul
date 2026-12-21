"""Entités numériques pour la saisie des remplissages et du prix du litre."""
from __future__ import annotations

from homeassistant.components.number import NumberEntity, NumberMode
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import UnitOfVolume
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.restore_state import RestoreEntity

from ... import SuiviFioulManager
from .const import DEFAULT_FUEL_PRICE, DOMAIN


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Configure les entités numériques."""
    manager: SuiviFioulManager = hass.data[DOMAIN][entry.entry_id]
    async_add_entities(
        [
            FioulQuantiteRemplissageNumber(manager, entry),
            FioulPrixLitreNumber(manager, entry),
        ]
    )


class FioulQuantiteRemplissageNumber(NumberEntity):
    """Champ pour saisir le volume de fioul ajouté lors d'un remplissage."""

    _attr_has_entity_name = True
    _attr_translation_key = "quantite_remplissage"
    _attr_native_unit_of_measurement = UnitOfVolume.LITERS
    _attr_native_min_value = 0.0
    _attr_native_step = 1.0
    _attr_mode = NumberMode.BOX
    _attr_icon = "mdi:fuel"

    def __init__(self, manager: SuiviFioulManager, entry: ConfigEntry) -> None:
        self.manager = manager
        self._attr_unique_id = f"{entry.entry_id}_quantite_remplissage"
        self._attr_device_info = manager.device_info
        self._attr_native_max_value = manager.tank_capacity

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
    def native_value(self) -> float:
        return self.manager.refill_amount

    async def async_set_native_value(self, value: float) -> None:
        self.manager.refill_amount = value
        self.async_write_ha_state()


class FioulPrixLitreNumber(RestoreEntity, NumberEntity):
    """Champ pour régler et mémoriser le prix du litre de fioul."""

    _attr_has_entity_name = True
    _attr_translation_key = "prix_litre"
    _attr_native_unit_of_measurement = "EUR/L"
    _attr_native_min_value = 0.01
    _attr_native_max_value = 10.0
    _attr_native_step = 0.001
    _attr_mode = NumberMode.BOX
    _attr_icon = "mdi:tag-outline"

    def __init__(self, manager: SuiviFioulManager, entry: ConfigEntry) -> None:
        self.manager = manager
        self._attr_unique_id = f"{entry.entry_id}_prix_litre"
        self._attr_device_info = manager.device_info

    async def async_added_to_hass(self) -> None:
        await super().async_added_to_hass()
        last_state = await self.async_get_last_state()
        if last_state and last_state.state not in ("unknown", "unavailable"):
            try:
                self.manager.fuel_price = float(last_state.state)
            except ValueError:
                self.manager.fuel_price = DEFAULT_FUEL_PRICE

    @property
    def native_value(self) -> float:
        return self.manager.fuel_price

    async def async_set_native_value(self, value: float) -> None:
        self.manager.fuel_price = value
        self.async_write_ha_state()
