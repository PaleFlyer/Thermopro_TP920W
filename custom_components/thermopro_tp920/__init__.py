"""ThermoPro TP920 BLE thermometer, connected through any Home Assistant Bluetooth adapter or proxy."""

from __future__ import annotations

from homeassistant.const import EVENT_HOMEASSISTANT_STOP, Platform
from homeassistant.core import Event, HomeAssistant
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers import entity_registry as er

from .const import (
    CONF_FAHRENHEIT_DISPLAY,
    CONF_GRILLS,
    DEFAULT_FAHRENHEIT_DISPLAY,
    DOMAIN,
    grill_slug,
    parse_grills,
)
from .coordinator import TP920ConfigEntry, TP920Coordinator

CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)

PLATFORMS: list[Platform] = [
    Platform.BINARY_SENSOR,
    Platform.SELECT,
    Platform.SENSOR,
    Platform.SWITCH,
]


async def async_setup_entry(hass: HomeAssistant, entry: TP920ConfigEntry) -> bool:
    """Set up a ThermoPro TP920 from a config entry."""
    address = entry.unique_id
    assert address is not None
    coordinator = TP920Coordinator(
        hass,
        entry,
        address.upper(),
        entry.options.get(CONF_FAHRENHEIT_DISPLAY, DEFAULT_FAHRENHEIT_DISPLAY),
        tuple(parse_grills(entry.options.get(CONF_GRILLS))),
    )
    entry.runtime_data = coordinator
    _async_remove_stale_grill_entities(hass, entry, coordinator)

    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    entry.async_on_unload(entry.add_update_listener(_async_update_listener))
    # Start only after every platform has subscribed, so no update is missed.
    entry.async_on_unload(coordinator.async_start())
    entry.async_on_unload(coordinator.async_shutdown)

    async def _async_stop(event: Event) -> None:
        await coordinator.async_shutdown()

    entry.async_on_unload(
        hass.bus.async_listen_once(EVENT_HOMEASSISTANT_STOP, _async_stop)
    )
    return True


def _async_remove_stale_grill_entities(
    hass: HomeAssistant, entry: TP920ConfigEntry, coordinator: TP920Coordinator
) -> None:
    """Remove grill entities for grills that were renamed or deleted in the options."""
    prefix = f"{coordinator.address}_grill"
    valid: set[str] = set()
    if coordinator.grills:
        valid.add(prefix)
        for grill in coordinator.grills:
            slug = grill_slug(grill)
            valid.update(f"{prefix}_{slug}_probe_{number}" for number in (1, 2))
    registry = er.async_get(hass)
    for registry_entry in er.async_entries_for_config_entry(registry, entry.entry_id):
        unique_id = registry_entry.unique_id
        if unique_id.startswith(prefix) and unique_id not in valid:
            registry.async_remove(registry_entry.entity_id)


async def _async_update_listener(hass: HomeAssistant, entry: TP920ConfigEntry) -> None:
    """Reload when the options change so the new settings apply."""
    await hass.config_entries.async_reload(entry.entry_id)


async def async_unload_entry(hass: HomeAssistant, entry: TP920ConfigEntry) -> bool:
    """Unload a config entry."""
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
