
"""Constantes pour l'intégration Suivi Fioul."""

DOMAIN = "suivi_fioul"

CONF_POWER_ENTITY = "power_entity"
CONF_POWER_THRESHOLD = "power_threshold"
CONF_NOZZLE_FLOW = "nozzle_flow"
CONF_TANK_CAPACITY = "tank_capacity"
CONF_INITIAL_LEVEL = "initial_level"

# Conservé uniquement pour la compatibilité lors de la migration depuis l'ancienne version
CONF_BURNER_ENTITY = "burner_entity"

DEFAULT_POWER_THRESHOLD = 100.0
DEFAULT_NOZZLE_FLOW = 2.15
DEFAULT_TANK_CAPACITY = 2000.0
DEFAULT_INITIAL_LEVEL = 1000.0
DEFAULT_FUEL_PRICE = 1.20

PLATFORMS = ["binary_sensor", "sensor", "number", "button"]
