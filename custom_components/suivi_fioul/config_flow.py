"""Assistant de configuration graphique pour Suivi Fioul."""
from __future__ import annotations

from typing import Any

import voluptuous as vol

from homeassistant.config_entries import (
    ConfigEntry,
    ConfigFlow,
    ConfigFlowResult,
    OptionsFlow,
)
from homeassistant.const import UnitOfPower
from homeassistant.core import callback
from homeassistant.helpers.selector import (
    EntitySelector,
    EntitySelectorConfig,
    NumberSelector,
    NumberSelectorConfig,
    NumberSelectorMode,
)

from .const import (
    CONF_INITIAL_LEVEL,
    CONF_MIN_CYCLE_ALARM,
    CONF_NOZZLE_FLOW,
    CONF_POST_VENTILATION,
    CONF_POWER_ENTITY,
    CONF_POWER_THRESHOLD,
    CONF_PRE_HEATING,
    CONF_SCAN_INTERVAL,
    CONF_TANK_CAPACITY,
    DEFAULT_INITIAL_LEVEL,
    DEFAULT_MIN_CYCLE_ALARM,
    DEFAULT_NOZZLE_FLOW,
    DEFAULT_POST_VENTILATION,
    DEFAULT_POWER_THRESHOLD,
    DEFAULT_PRE_HEATING,
    DEFAULT_SCAN_INTERVAL,
    DEFAULT_TANK_CAPACITY,
    DOMAIN,
)


class SuiviFioulConfigFlow(ConfigFlow, domain=DOMAIN):
    """Gère la création de l'intégration depuis l'interface."""

    VERSION = 1

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Première étape de configuration."""
        if user_input is not None:
            return self.async_create_entry(
                title="Cuve Fioul",
                data=user_input,
            )

        schema = vol.Schema(
            {
                vol.Required(CONF_POWER_ENTITY): EntitySelector(
                    EntitySelectorConfig(domain="sensor", device_class="power")
                ),
                vol.Required(
                    CONF_POWER_THRESHOLD, default=DEFAULT_POWER_THRESHOLD
                ): NumberSelector(
                    NumberSelectorConfig(
                        min=0.0,
                        max=10000.0,
                        step=1.0,
                        unit_of_measurement=UnitOfPower.WATT,
                        mode=NumberSelectorMode.BOX,
                    )
                ),
                vol.Required(
                    CONF_SCAN_INTERVAL, default=DEFAULT_SCAN_INTERVAL
                ): NumberSelector(
                    NumberSelectorConfig(
                        min=1,
                        max=60,
                        step=1,
                        unit_of_measurement="s",
                        mode=NumberSelectorMode.BOX,
                    )
                ),
                vol.Required(
                    CONF_PRE_HEATING, default=DEFAULT_PRE_HEATING
                ): NumberSelector(
                    NumberSelectorConfig(
                        min=0,
                        max=120,
                        step=1,
                        unit_of_measurement="s",
                        mode=NumberSelectorMode.BOX,
                    )
                ),
                vol.Required(
                    CONF_POST_VENTILATION, default=DEFAULT_POST_VENTILATION
                ): NumberSelector(
                    NumberSelectorConfig(
                        min=0,
                        max=120,
                        step=1,
                        unit_of_measurement="s",
                        mode=NumberSelectorMode.BOX,
                    )
                ),
                vol.Required(
                    CONF_MIN_CYCLE_ALARM, default=DEFAULT_MIN_CYCLE_ALARM
                ): NumberSelector(
                    NumberSelectorConfig(
                        min=0,
                        max=300,
                        step=1,
                        unit_of_measurement="s",
                        mode=NumberSelectorMode.BOX,
                    )
                ),
                vol.Required(
                    CONF_NOZZLE_FLOW, default=DEFAULT_NOZZLE_FLOW
                ): NumberSelector(
                    NumberSelectorConfig(
                        min=0.1,
                        max=50.0,
                        step=0.01,
                        unit_of_measurement="L/h",
                        mode=NumberSelectorMode.BOX,
                    )
                ),
                vol.Required(
                    CONF_TANK_CAPACITY, default=DEFAULT_TANK_CAPACITY
                ): NumberSelector(
                    NumberSelectorConfig(
                        min=50,
                        max=50000,
                        step=10,
                        unit_of_measurement="L",
                        mode=NumberSelectorMode.BOX,
                    )
                ),
                vol.Required(
                    CONF_INITIAL_LEVEL, default=DEFAULT_INITIAL_LEVEL
                ): NumberSelector(
                    NumberSelectorConfig(
                        min=0,
                        max=50000,
                        step=1,
                        unit_of_measurement="L",
                        mode=NumberSelectorMode.BOX,
                    )
                ),
            }
        )

        return self.async_show_form(step_id="user", data_schema=schema)

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: ConfigEntry) -> OptionsFlow:
        """Retourne le flux de modification des options."""
        return SuiviFioulOptionsFlow()


class SuiviFioulOptionsFlow(OptionsFlow):
    """Permet de modifier les paramètres et le niveau actuel après installation."""

    async def async_step_init(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Formulaire des options."""
        manager = self.hass.data.get(DOMAIN, {}).get(self.config_entry.entry_id)

        if user_input is not None:
            # Extrait le niveau saisi pour l'appliquer directement au manager actif
            # sans perturber la restauration automatique (RestoreEntity) au redémarrage
            new_level = user_input.pop(CONF_INITIAL_LEVEL, None)
            if new_level is not None and manager is not None:
                manager.set_tank_level(float(new_level))

            return self.async_create_entry(title="", data=user_input)

        current = {**self.config_entry.data, **self.config_entry.options}

        current_tank_level = (
            round(manager.tank_level, 1)
            if manager is not None
            else current.get(CONF_INITIAL_LEVEL, DEFAULT_INITIAL_LEVEL)
        )

        power_default = current.get(CONF_POWER_ENTITY)
        power_selector_key = (
            vol.Required(CONF_POWER_ENTITY, default=power_default)
            if power_default
            else vol.Required(CONF_POWER_ENTITY)
        )

        schema = vol.Schema(
            {
                power_selector_key: EntitySelector(
                    EntitySelectorConfig(domain="sensor", device_class="power")
                ),
                vol.Required(
                    CONF_POWER_THRESHOLD,
                    default=current.get(CONF_POWER_THRESHOLD, DEFAULT_POWER_THRESHOLD),
                ): NumberSelector(
                    NumberSelectorConfig(
                        min=0.0,
                        max=10000.0,
                        step=1.0,
                        unit_of_measurement=UnitOfPower.WATT,
                        mode=NumberSelectorMode.BOX,
                    )
                ),
                vol.Required(
                    CONF_SCAN_INTERVAL,
                    default=current.get(CONF_SCAN_INTERVAL, DEFAULT_SCAN_INTERVAL),
                ): NumberSelector(
                    NumberSelectorConfig(
                        min=1,
                        max=60,
                        step=1,
                        unit_of_measurement="s",
                        mode=NumberSelectorMode.BOX,
                    )
                ),
                vol.Required(
                    CONF_PRE_HEATING,
                    default=current.get(CONF_PRE_HEATING, DEFAULT_PRE_HEATING),
                ): NumberSelector(
                    NumberSelectorConfig(
                        min=0,
                        max=120,
                        step=1,
                        unit_of_measurement="s",
                        mode=NumberSelectorMode.BOX,
                    )
                ),
                vol.Required(
                    CONF_POST_VENTILATION,
                    default=current.get(CONF_POST_VENTILATION, DEFAULT_POST_VENTILATION),
                ): NumberSelector(
                    NumberSelectorConfig(
                        min=0,
                        max=120,
                        step=1,
                        unit_of_measurement="s",
                        mode=NumberSelectorMode.BOX,
                    )
                ),
                vol.Required(
                    CONF_MIN_CYCLE_ALARM,
                    default=current.get(CONF_MIN_CYCLE_ALARM, DEFAULT_MIN_CYCLE_ALARM),
                ): NumberSelector(
                    NumberSelectorConfig(
                        min=0,
                        max=300,
                        step=1,
                        unit_of_measurement="s",
                        mode=NumberSelectorMode.BOX,
                    )
                ),
                vol.Required(
                    CONF_NOZZLE_FLOW,
                    default=current.get(CONF_NOZZLE_FLOW, DEFAULT_NOZZLE_FLOW),
                ): NumberSelector(
                    NumberSelectorConfig(
                        min=0.1,
                        max=50.0,
                        step=0.01,
                        unit_of_measurement="L/h",
                        mode=NumberSelectorMode.BOX,
                    )
                ),
                vol.Required(
                    CONF_TANK_CAPACITY,
                    default=current.get(CONF_TANK_CAPACITY, DEFAULT_TANK_CAPACITY),
                ): NumberSelector(
                    NumberSelectorConfig(
                        min=50,
                        max=50000,
                        step=10,
                        unit_of_measurement="L",
                        mode=NumberSelectorMode.BOX,
                    )
                ),
                vol.Required(
                    CONF_INITIAL_LEVEL,
                    default=current_tank_level,
                ): NumberSelector(
                    NumberSelectorConfig(
                        min=0,
                        max=50000,
                        step=1,
                        unit_of_measurement="L",
                        mode=NumberSelectorMode.BOX,
                    )
                ),
            }
        )

        return self.async_show_form(step_id="init", data_schema=schema)
