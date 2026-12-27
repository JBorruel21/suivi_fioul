"""Initialisation de l'intégration Suivi Fioul."""
from __future__ import annotations

from datetime import datetime, timedelta
import logging

import voluptuous as vol

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import STATE_ON, STATE_UNAVAILABLE, STATE_UNKNOWN
from homeassistant.core import Event, HomeAssistant, ServiceCall, callback
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.event import (
    async_track_state_change_event,
    async_track_time_change,
    async_track_time_interval,
)
from homeassistant.util import dt as dt_util

from .const import (
    CONF_BURNER_ENTITY,
    CONF_INITIAL_LEVEL,
    CONF_MIN_CYCLE_ALARM,
    CONF_NOZZLE_FLOW,
    CONF_POST_VENTILATION,
    CONF_POWER_ENTITY,
    CONF_POWER_THRESHOLD,
    CONF_PRE_HEATING,
    CONF_SCAN_INTERVAL,
    CONF_TANK_CAPACITY,
    DEFAULT_FUEL_PRICE,
    DEFAULT_INITIAL_LEVEL,
    DEFAULT_MIN_CYCLE_ALARM,
    DEFAULT_POST_VENTILATION,
    DEFAULT_POWER_THRESHOLD,
    DEFAULT_PRE_HEATING,
    DEFAULT_SCAN_INTERVAL,
    DOMAIN,
    PLATFORMS,
)

_LOGGER = logging.getLogger(__name__)

SERVICE_INIT_COUNTERS = "initialiser_compteurs"

SERVICE_INIT_SCHEMA = vol.Schema(
    {
        vol.Optional("heures_totales"): cv.positive_float,
        vol.Optional("heures_quotidiennes"): cv.positive_float,
        vol.Optional("consommation_totale"): cv.positive_float,
        vol.Optional("consommation_quotidienne"): cv.positive_float,
        vol.Optional("cout_total"): cv.positive_float,
        vol.Optional("cout_quotidien"): cv.positive_float,
        vol.Optional("niveau_cuve"): cv.positive_float,
    }
)


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Configure l'intégration depuis une entrée de configuration."""
    hass.data.setdefault(DOMAIN, {})
    manager = SuiviFioulManager(hass, entry)
    hass.data[DOMAIN][entry.entry_id] = manager

    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    manager.start_tracking()

    if not hass.services.has_service(DOMAIN, SERVICE_INIT_COUNTERS):

        async def handle_init_counters(call: ServiceCall) -> None:
            for mgr in hass.data.get(DOMAIN, {}).values():
                if isinstance(mgr, SuiviFioulManager):
                    mgr.set_counters(
                        total_hours=call.data.get("heures_totales"),
                        daily_hours=call.data.get("heures_quotidiennes"),
                        total_consumed=call.data.get("consommation_totale"),
                        daily_consumed=call.data.get("consommation_quotidienne"),
                        total_cost=call.data.get("cout_total"),
                        daily_cost=call.data.get("cout_quotidien"),
                        tank_level=call.data.get("niveau_cuve"),
                    )

        hass.services.async_register(
            DOMAIN,
            SERVICE_INIT_COUNTERS,
            handle_init_counters,
            schema=SERVICE_INIT_SCHEMA,
        )

    entry.async_on_unload(entry.add_update_listener(async_reload_entry))
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Décharge l'intégration."""
    manager: SuiviFioulManager = hass.data[DOMAIN][entry.entry_id]
    manager.stop_tracking()

    unload_ok = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    if unload_ok:
        hass.data[DOMAIN].pop(entry.entry_id)
        if not hass.data[DOMAIN]:
            hass.services.async_remove(DOMAIN, SERVICE_INIT_COUNTERS)
    return unload_ok


async def async_reload_entry(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Recharge l'intégration lorsque les options sont modifiées."""
    await hass.config_entries.async_reload(entry.entry_id)


class SuiviFioulManager:
    """Gestionnaire central des calculs et états de la cuve à fioul."""

    def __init__(self, hass: HomeAssistant, entry: ConfigEntry) -> None:
        self.hass = hass
        self.entry = entry

        data = {**entry.data, **entry.options}
        self.source_entity: str = data.get(CONF_POWER_ENTITY) or data[CONF_BURNER_ENTITY]
        self._is_legacy_binary: bool = CONF_POWER_ENTITY not in data
        self.power_threshold: float = float(
            data.get(CONF_POWER_THRESHOLD, DEFAULT_POWER_THRESHOLD)
        )
        self.scan_interval: float = float(
            data.get(CONF_SCAN_INTERVAL, DEFAULT_SCAN_INTERVAL)
        )
        self.pre_heating_seconds: float = float(
            data.get(CONF_PRE_HEATING, DEFAULT_PRE_HEATING)
        )
        self.post_ventilation_seconds: float = float(
            data.get(CONF_POST_VENTILATION, DEFAULT_POST_VENTILATION)
        )
        self.min_cycle_seconds: float = float(
            data.get(CONF_MIN_CYCLE_ALARM, DEFAULT_MIN_CYCLE_ALARM)
        )
        self.nozzle_flow: float = float(data[CONF_NOZZLE_FLOW])
        self.tank_capacity: float = float(data[CONF_TANK_CAPACITY])
        self.initial_level: float = float(
            data.get(CONF_INITIAL_LEVEL, DEFAULT_INITIAL_LEVEL)
        )

        self.is_burner_on: bool = False
        self.burner_fault: bool = False
        self.last_cycle_duration: float = 0.0

        self.total_hours: float = 0.0
        self.total_consumed: float = 0.0
        self.total_cost: float = 0.0

        self.daily_hours: float = 0.0
        self.daily_consumed: float = 0.0
        self.daily_cost: float = 0.0

        self.tank_level: float = min(self.tank_capacity, max(0.0, self.initial_level))
        self.fuel_price: float = DEFAULT_FUEL_PRICE
        self.refill_amount: float = 0.0

        self._cycle_start: datetime | None = None
        self._cycle_fuel_seconds_accounted: float = 0.0
        self._listeners: list = []
        self._unsub_state = None
        self._unsub_timer = None
        self._unsub_midnight = None

    @property
    def effective_min_cycle_seconds(self) -> float:
        """Seuil effectif d'alerte compensant l'intervalle d'échantillonnage de la sonde."""
        if self.min_cycle_seconds <= 0:
            return 0.0
        return self.min_cycle_seconds + self.scan_interval

    @property
    def device_info(self) -> DeviceInfo:
        return DeviceInfo(
            identifiers={(DOMAIN, self.entry.entry_id)},
            name=self.entry.title or "Cuve Fioul",
            manufacturer="Suivi Fioul",
            model=f"Cuve {int(self.tank_capacity)} L ({self.nozzle_flow} L/h)",
        )

    @property
    def tank_percentage(self) -> float:
        if self.tank_capacity <= 0:
            return 0.0
        pct = (self.tank_level / self.tank_capacity) * 100.0
        return round(max(0.0, min(100.0, pct)), 1)

    def _evaluate_burner_state(self, state_value: str | None) -> bool:
        """Évalue si le brûleur est en marche selon la puissance (W) ou l'état."""
        if state_value in (None, STATE_UNAVAILABLE, STATE_UNKNOWN):
            return False
        if self._is_legacy_binary:
            return state_value == STATE_ON
        try:
            return float(state_value) >= self.power_threshold
        except ValueError:
            return False

    @callback
    def register_listener(self, listener) -> None:
        self._listeners.append(listener)

    @callback
    def unregister_listener(self, listener) -> None:
        if listener in self._listeners:
            self._listeners.remove(listener)

    @callback
    def _notify_listeners(self) -> None:
        for listener in self._listeners:
            listener()

    @callback
    def set_tank_level(self, level: float) -> None:
        """Définit manuellement le volume de fioul contenu dans la cuve."""
        self.tank_level = min(self.tank_capacity, max(0.0, float(level)))
        self._notify_listeners()

    @callback
    def set_counters(
        self,
        total_hours: float | None = None,
        daily_hours: float | None = None,
        total_consumed: float | None = None,
        daily_consumed: float | None = None,
        total_cost: float | None = None,
        daily_cost: float | None = None,
        tank_level: float | None = None,
    ) -> None:
        """Initialise manuellement les compteurs et force la sauvegarde."""
        if total_hours is not None:
            self.total_hours = float(total_hours)
        if daily_hours is not None:
            self.daily_hours = float(daily_hours)
        if total_consumed is not None:
            self.total_consumed = float(total_consumed)
        if daily_consumed is not None:
            self.daily_consumed = float(daily_consumed)
        if total_cost is not None:
            self.total_cost = float(total_cost)
        if daily_cost is not None:
            self.daily_cost = float(daily_cost)
        if tank_level is not None:
            self.tank_level = min(self.tank_capacity, max(0.0, float(tank_level)))
        self._notify_listeners()

    def start_tracking(self) -> None:
        now = dt_util.utcnow()
        state = self.hass.states.get(self.source_entity)
        self.is_burner_on = self._evaluate_burner_state(state.state if state else None)
        if self.is_burner_on:
            self._cycle_start = now
            self._cycle_fuel_seconds_accounted = 0.0

        self._unsub_state = async_track_state_change_event(
            self.hass, [self.source_entity], self._handle_source_change
        )
        timer_step = max(1, int(self.scan_interval))
        self._unsub_timer = async_track_time_interval(
            self.hass, self._handle_timer, timedelta(seconds=timer_step)
        )
        self._unsub_midnight = async_track_time_change(
            self.hass, self._handle_midnight_reset, hour=0, minute=0, second=0
        )
        self._notify_listeners()

    def stop_tracking(self) -> None:
        if self.is_burner_on:
            self._accumulate_runtime(dt_util.utcnow())
        if self._unsub_state:
            self._unsub_state()
        if self._unsub_timer:
            self._unsub_timer()
        if self._unsub_midnight:
            self._unsub_midnight()

    @callback
    def _handle_midnight_reset(self, now: datetime) -> None:
        if self.is_burner_on and self._cycle_start is not None:
            self._accumulate_runtime(now)

        self.daily_hours = 0.0
        self.daily_consumed = 0.0
        self.daily_cost = 0.0
        self._notify_listeners()

    @callback
    def _handle_source_change(self, event: Event) -> None:
        now = dt_util.utcnow()
        new_state = event.data.get("new_state")
        new_is_on = self._evaluate_burner_state(new_state.state if new_state else None)

        if self.is_burner_on and not new_is_on:
            self._finalize_cycle(now)
        elif not self.is_burner_on and new_is_on:
            self.is_burner_on = True
            self._cycle_start = now
            self._cycle_fuel_seconds_accounted = 0.0

        self._notify_listeners()

    @callback
    def _handle_timer(self, now: datetime) -> None:
        if self.is_burner_on and self._cycle_start is not None:
            state = self.hass.states.get(self.source_entity)
            if self._evaluate_burner_state(state.state if state else None):
                self._accumulate_runtime(now)
            else:
                self._finalize_cycle(now)
            self._notify_listeners()

    def _accumulate_runtime(self, now: datetime) -> None:
        """Comptabilise le fioul uniquement après la phase de pré-ventilation."""
        if self._cycle_start is None:
            return

        total_cycle_elapsed = (now - self._cycle_start).total_seconds()
        effective_fuel_seconds = max(0.0, total_cycle_elapsed - self.pre_heating_seconds)
        delta_fuel_seconds = effective_fuel_seconds - self._cycle_fuel_seconds_accounted

        if delta_fuel_seconds <= 0:
            return

        self._cycle_fuel_seconds_accounted = effective_fuel_seconds
        self._add_fuel_consumption(delta_fuel_seconds)

    def _finalize_cycle(self, now: datetime) -> None:
        """Clôture le cycle, retire la post-ventilation et vérifie la mise en sécurité."""
        if self._cycle_start is not None:
            total_cycle_duration = (now - self._cycle_start).total_seconds()
            self.last_cycle_duration = round(total_cycle_duration, 1)

            final_fuel_seconds = max(
                0.0,
                total_cycle_duration
                - self.pre_heating_seconds
                - self.post_ventilation_seconds,
            )
            delta_fuel_seconds = final_fuel_seconds - self._cycle_fuel_seconds_accounted

            if delta_fuel_seconds != 0:
                self._add_fuel_consumption(delta_fuel_seconds)

            threshold_alarm = self.effective_min_cycle_seconds
            if threshold_alarm > 0 and total_cycle_duration < threshold_alarm:
                self.burner_fault = True
            else:
                self.burner_fault = False

        self.is_burner_on = False
        self._cycle_start = None
        self._cycle_fuel_seconds_accounted = 0.0

    def _add_fuel_consumption(self, seconds: float) -> None:
        """Ajoute ou corrige les heures de flamme, litres et coûts."""
        hours = seconds / 3600.0
        liters = hours * self.nozzle_flow
        cost = liters * self.fuel_price

        self.total_hours = max(0.0, self.total_hours + hours)
        self.total_consumed = max(0.0, self.total_consumed + liters)
        self.total_cost = max(0.0, self.total_cost + cost)

        self.daily_hours = max(0.0, self.daily_hours + hours)
        self.daily_consumed = max(0.0, self.daily_consumed + liters)
        self.daily_cost = max(0.0, self.daily_cost + cost)

        self.tank_level = min(self.tank_capacity, max(0.0, self.tank_level - liters))

    @callback
    def apply_refill(self) -> None:
        if self.refill_amount <= 0:
            return
        self.tank_level = min(self.tank_capacity, self.tank_level + self.refill_amount)
        self.refill_amount = 0.0
        self._notify_listeners()

    @callback
    def set_full_tank(self) -> None:
        self.tank_level = self.tank_capacity
        self.refill_amount = 0.0
        self._notify_listeners()
