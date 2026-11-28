"""Select entity that says which grill the thermometer is being used on."""

from __future__ import annotations

from homeassistant.components.select import SelectEntity
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback
from homeassistant.helpers.restore_state import RestoreEntity

from .coordinator import TP920ConfigEntry, TP920Coordinator
from .entity import TP920Entity


async def async_setup_entry(
    hass: HomeAssistant,
    entry: TP920ConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up the grill selector (only when grills are configured)."""
    coordinator = entry.runtime_data
    if coordinator.grills:
        async_add_entities([TP920GrillSelect(coordinator)])


class TP920GrillSelect(TP920Entity, SelectEntity, RestoreEntity):
    """Pick the grill in use; the per-grill sensors follow this selection."""

    _attr_name = "Grill"
    _attr_icon = "mdi:grill"

    def __init__(self, coordinator: TP920Coordinator) -> None:
        super().__init__(coordinator, "grill")
        self._attr_options = list(coordinator.grills)

    @property
    def available(self) -> bool:
        return True

    @property
    def current_option(self) -> str | None:
        return self.coordinator.selected_grill

    async def async_added_to_hass(self) -> None:
        await super().async_added_to_hass()
        last_state = await self.async_get_last_state()
        if last_state is not None and last_state.state in self.coordinator.grills:
            self.coordinator.async_select_grill(last_state.state)

    async def async_select_option(self, option: str) -> None:
        self.coordinator.async_select_grill(option)
