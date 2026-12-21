"""Capteurs pour l'intégration Suivi Fioul."""
from __future__ import annotations

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorStateClass,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import PERCENTAGE, UnitOfTime, UnitOfVolume
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.restore_state import RestoreEntity
from homeassistant.util import dt as dt_util

from ... import SuiviFioulManager
from .const import DOMAIN


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Configure les capteurs de l'intégration."""
    manager: SuiviFioulManager = hass.data[DOMAIN][entry.entry_id]

    async_add_entities(
        [
            FioulConsommationTotaleSensor(manager, entry),
            FioulConsommationQuotidienneSensor(manager, entry),
            FioulNiveauCuveSensor(manager, entry),
            FioulPourcentageCuveSensor(manager, entry),
            FioulTempsFonctionnementSensor(manager, entry),
            FioulTempsFonctionnementQuotidienSensor(manager, entry),
            FioulCoutTotalSensor(manager, entry),
            FioulCoutQuotidienSensor(manager, entry),
        ]
    )


class BaseFioulSensor(RestoreEntity, SensorEntity):
    """Classe de base avec restauration d'état au redémarrage."""

    _attr_has_entity_name = True

    def __init__(self, manager: SuiviFioulManager, entry: ConfigEntry) -> None:
        self.manager = manager
        self._attr_device_info = manager.device_info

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

    @staticmethod
    def _is_same_local_day(last_updated) -> bool:
        """Vérifie si la dernière mise à jour date d'aujourd'hui (heure locale)."""
        if last_updated is None:
            return False
        today = dt_util.now().date()
        last_date = dt_util.as_local(last_updated).date()
        return today == last_date


class FioulConsommationTotaleSensor(BaseFioulSensor):
    """Consommation cumulée de fioul (compatible tableau de bord Énergie)."""

    _attr_translation_key = "consommation_totale"
    _attr_device_class = SensorDeviceClass.VOLUME
    _attr_state_class = SensorStateClass.TOTAL_INCREASING
    _attr_native_unit_of_measurement = UnitOfVolume.LITERS
    _attr_suggested_display_precision = 2
    _attr_icon = "mdi:fire"

    def __init__(self, manager: SuiviFioulManager, entry: ConfigEntry) -> None:
        super().__init__(manager, entry)
        self._attr_unique_id = f"{entry.entry_id}_consommation_totale"

    async def async_added_to_hass(self) -> None:
        await super().async_added_to_hass()
        last_state = await self.async_get_last_state()
        if last_state and last_state.state not in ("unknown", "unavailable"):
            try:
                self.manager.total_consumed = float(last_state.state)
            except ValueError:
                pass

    @property
    def native_value(self) -> float:
        return round(self.manager.total_consumed, 3)


class FioulConsommationQuotidienneSensor(BaseFioulSensor):
    """Consommation de fioul du jour (remise à zéro à minuit)."""

    _attr_translation_key = "consommation_quotidienne"
    _attr_device_class = SensorDeviceClass.VOLUME
    _attr_state_class = SensorStateClass.TOTAL_INCREASING
    _attr_native_unit_of_measurement = UnitOfVolume.LITERS
    _attr_suggested_display_precision = 2
    _attr_icon = "mdi:fire-circle"

    def __init__(self, manager: SuiviFioulManager, entry: ConfigEntry) -> None:
        super().__init__(manager, entry)
        self._attr_unique_id = f"{entry.entry_id}_consommation_quotidienne"

    async def async_added_to_hass(self) -> None:
        await super().async_added_to_hass()
        last_state = await self.async_get_last_state()
        if (
            last_state
            and last_state.state not in ("unknown", "unavailable")
            and self._is_same_local_day(last_state.last_updated)
        ):
            try:
                self.manager.daily_consumed = float(last_state.state)
            except ValueError:
                pass

    @property
    def native_value(self) -> float:
        return round(self.manager.daily_consumed, 3)


class FioulNiveauCuveSensor(BaseFioulSensor):
    """Volume de fioul restant dans la cuve."""

    _attr_translation_key = "niveau_cuve"
    _attr_device_class = SensorDeviceClass.VOLUME_STORAGE
    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_native_unit_of_measurement = UnitOfVolume.LITERS
    _attr_suggested_display_precision = 1
    _attr_icon = "mdi:storage-tank"

    def __init__(self, manager: SuiviFioulManager, entry: ConfigEntry) -> None:
        super().__init__(manager, entry)
        self._attr_unique_id = f"{entry.entry_id}_niveau_cuve"

    async def async_added_to_hass(self) -> None:
        await super().async_added_to_hass()
        last_state = await self.async_get_last_state()
        if last_state and last_state.state not in ("unknown", "unavailable"):
            try:
                self.manager.tank_level = float(last_state.state)
            except ValueError:
                pass

    @property
    def native_value(self) -> float:
        return round(self.manager.tank_level, 2)

    @property
    def extra_state_attributes(self) -> dict[str, float]:
        """Expose la capacité maximale de la cuve en attribut."""
        return {"capacite_cuve": self.manager.tank_capacity}



class FioulPourcentageCuveSensor(BaseFioulSensor):
    """Pourcentage de remplissage de la cuve."""

    _attr_translation_key = "pourcentage_cuve"
    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_native_unit_of_measurement = PERCENTAGE
    _attr_suggested_display_precision = 1
    _attr_icon = "mdi:gauge"

    def __init__(self, manager: SuiviFioulManager, entry: ConfigEntry) -> None:
        super().__init__(manager, entry)
        self._attr_unique_id = f"{entry.entry_id}_pourcentage_cuve"

    @property
    def native_value(self) -> float:
        return self.manager.tank_percentage


class FioulTempsFonctionnementSensor(BaseFioulSensor):
    """Temps cumulé de fonctionnement du brûleur."""

    _attr_translation_key = "temps_fonctionnement"
    _attr_device_class = SensorDeviceClass.DURATION
    _attr_state_class = SensorStateClass.TOTAL_INCREASING
    _attr_native_unit_of_measurement = UnitOfTime.HOURS
    _attr_suggested_display_precision = 2
    _attr_icon = "mdi:timer-outline"

    def __init__(self, manager: SuiviFioulManager, entry: ConfigEntry) -> None:
        super().__init__(manager, entry)
        self._attr_unique_id = f"{entry.entry_id}_temps_fonctionnement"

    async def async_added_to_hass(self) -> None:
        await super().async_added_to_hass()
        last_state = await self.async_get_last_state()
        if last_state and last_state.state not in ("unknown", "unavailable"):
            try:
                self.manager.total_hours = float(last_state.state)
            except ValueError:
                pass

    @property
    def native_value(self) -> float:
        return round(self.manager.total_hours, 3)


class FioulTempsFonctionnementQuotidienSensor(BaseFioulSensor):
    """Temps de fonctionnement du brûleur aujourd'hui (remis à zéro à minuit)."""

    _attr_translation_key = "temps_fonctionnement_quotidien"
    _attr_device_class = SensorDeviceClass.DURATION
    _attr_state_class = SensorStateClass.TOTAL_INCREASING
    _attr_native_unit_of_measurement = UnitOfTime.HOURS
    _attr_suggested_display_precision = 2
    _attr_icon = "mdi:timer-sand"

    def __init__(self, manager: SuiviFioulManager, entry: ConfigEntry) -> None:
        super().__init__(manager, entry)
        self._attr_unique_id = f"{entry.entry_id}_temps_fonctionnement_quotidien"

    async def async_added_to_hass(self) -> None:
        await super().async_added_to_hass()
        last_state = await self.async_get_last_state()
        if (
            last_state
            and last_state.state not in ("unknown", "unavailable")
            and self._is_same_local_day(last_state.last_updated)
        ):
            try:
                self.manager.daily_hours = float(last_state.state)
            except ValueError:
                pass

    @property
    def native_value(self) -> float:
        return round(self.manager.daily_hours, 3)


class FioulCoutTotalSensor(BaseFioulSensor):
    """Coût cumulé du fioul consommé."""

    _attr_translation_key = "cout_total"
    _attr_device_class = SensorDeviceClass.MONETARY
    _attr_state_class = SensorStateClass.TOTAL_INCREASING
    _attr_native_unit_of_measurement = "EUR"
    _attr_suggested_display_precision = 2
    _attr_icon = "mdi:currency-eur"

    def __init__(self, manager: SuiviFioulManager, entry: ConfigEntry) -> None:
        super().__init__(manager, entry)
        self._attr_unique_id = f"{entry.entry_id}_cout_total"

    async def async_added_to_hass(self) -> None:
        await super().async_added_to_hass()
        last_state = await self.async_get_last_state()
        if last_state and last_state.state not in ("unknown", "unavailable"):
            try:
                self.manager.total_cost = float(last_state.state)
            except ValueError:
                pass

    @property
    def native_value(self) -> float:
        return round(self.manager.total_cost, 2)


class FioulCoutQuotidienSensor(BaseFioulSensor):
    """Coût du fioul consommé aujourd'hui (remis à zéro à minuit)."""

    _attr_translation_key = "cout_quotidien"
    _attr_device_class = SensorDeviceClass.MONETARY
    _attr_state_class = SensorStateClass.TOTAL_INCREASING
    _attr_native_unit_of_measurement = "EUR"
    _attr_suggested_display_precision = 2
    _attr_icon = "mdi:cash-clock"

    def __init__(self, manager: SuiviFioulManager, entry: ConfigEntry) -> None:
        super().__init__(manager, entry)
        self._attr_unique_id = f"{entry.entry_id}_cout_quotidien"

    async def async_added_to_hass(self) -> None:
        await super().async_added_to_hass()
        last_state = await self.async_get_last_state()
        if (
            last_state
            and last_state.state not in ("unknown", "unavailable")
            and self._is_same_local_day(last_state.last_updated)
        ):
            try:
                self.manager.daily_cost = float(last_state.state)
            except ValueError:
                pass

    @property
    def native_value(self) -> float:
        return round(self.manager.daily_cost, 2)
