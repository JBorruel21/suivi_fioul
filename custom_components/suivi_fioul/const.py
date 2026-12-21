"""Constantes pour l'intégration Suivi Fioul."""

DOMAIN = "suivi_fioul"

CONF_BURNER_ENTITY = "burner_entity"
CONF_NOZZLE_FLOW = "nozzle_flow"
CONF_TANK_CAPACITY = "tank_capacity"
CONF_INITIAL_LEVEL = "initial_level"

DEFAULT_NOZZLE_FLOW = 2.15
DEFAULT_TANK_CAPACITY = 2000.0
DEFAULT_INITIAL_LEVEL = 1000.0
DEFAULT_FUEL_PRICE = 1.20

PLATFORMS = ["sensor", "number", "button"]
