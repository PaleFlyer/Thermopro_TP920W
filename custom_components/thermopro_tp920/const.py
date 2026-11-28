"""Constants for the ThermoPro TP920 integration."""

DOMAIN = "thermopro_tp920"

CONF_FAHRENHEIT_DISPLAY = "fahrenheit_display"
DEFAULT_FAHRENHEIT_DISPLAY = True

CONF_PROBE_ROLES = "probe_roles"
ROLES_AMBIENT_MEAT = "ambient_meat"  # probe 1 = ambient, probe 2 = meat
ROLES_MEAT_AMBIENT = "meat_ambient"  # probe 1 = meat, probe 2 = ambient
ROLES_BOTH_MEAT = "both_meat"  # probe 1 = meat 1, probe 2 = meat 2
PROBE_ROLES = (ROLES_AMBIENT_MEAT, ROLES_MEAT_AMBIENT, ROLES_BOTH_MEAT)
DEFAULT_PROBE_ROLES = ROLES_AMBIENT_MEAT

_PROBE_NAMES = {
    ROLES_AMBIENT_MEAT: ("Ambient", "Meat"),
    ROLES_MEAT_AMBIENT: ("Meat", "Ambient"),
    ROLES_BOTH_MEAT: ("Meat 1", "Meat 2"),
}


def probe_names(roles: str) -> tuple[str, str]:
    """Return the entity names for probe 1 and probe 2 for a role setting."""
    return _PROBE_NAMES.get(roles, _PROBE_NAMES[DEFAULT_PROBE_ROLES])


ADVERTISED_NAME_PREFIXES = ("thermopro", "tp920")
MANUFACTURER = "ThermoPro"
MODEL = "TP920W"

RETRY_BASE_SECONDS = 10
RETRY_MAX_SECONDS = 300
