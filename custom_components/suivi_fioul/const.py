"""Constantes pour l'intégration Suivi Fioul."""

DOMAIN = "suivi_fioul"

CONF_POWER_ENTITY = "power_entity"
CONF_POWER_THRESHOLD = "power_threshold"
CONF_NOZZLE_FLOW = "nozzle_flow"
CONF_TANK_CAPACITY = "tank_capacity"
CONF_INITIAL_LEVEL = "initial_level"

# Paramètres de précision et diagnostic du cycle brûleur
CONF_SCAN_INTERVAL = "scan_interval"
CONF_PRE_HEATING = "pre_heating_seconds"
CONF_POST_VENTILATION = "post_ventilation_seconds"
CONF_MIN_CYCLE_ALARM = "min_cycle_seconds"

# Compatibilité migration v1.x
CONF_BURNER_ENTITY = "burner_entity"

DEFAULT_POWER_THRESHOLD = 50.0
DEFAULT_NOZZLE_FLOW = 2.15
DEFAULT_TANK_CAPACITY = 2000.0
DEFAULT_INITIAL_LEVEL = 1000.0
DEFAULT_FUEL_PRICE = 1.20

DEFAULT_SCAN_INTERVAL = 10
DEFAULT_PRE_HEATING = 15
DEFAULT_POST_VENTILATION = 0
DEFAULT_MIN_CYCLE_ALARM = 45

PLATFORMS = ["binary_sensor", "sensor", "number", "button"]
