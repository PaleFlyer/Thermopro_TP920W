"""Temperature and battery sensors for the ThermoPro TP920."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorEntityDescription,
    SensorStateClass,
)
from homeassistant.const import PERCENTAGE, EntityCategory, UnitOfTemperature
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .const import CONF_PROBE_ROLES, DEFAULT_PROBE_ROLES, grill_slug, probe_names
from .coordinator import TP920ConfigEntry, TP920Coordinator
from .entity import TP920Entity
from .protocol import Reading


@dataclass(frozen=True, kw_only=True)
class TP920SensorDescription(SensorEntityDescription):
    """Sensor description with a value extractor."""

    value_fn: Callable[[Reading], float | int | None]


SENSORS: tuple[TP920SensorDescription, ...] = (
    TP920SensorDescription(
        key="probe_1",
        name="Probe 1",
        device_class=SensorDeviceClass.TEMPERATURE,
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=1,
        value_fn=lambda reading: reading.probe1,
    ),
    TP920SensorDescription(
        key="probe_2",
        name="Probe 2",
        device_class=SensorDeviceClass.TEMPERATURE,
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=1,
        value_fn=lambda reading: reading.probe2,
    ),
    TP920SensorDescription(
        key="battery",
        device_class=SensorDeviceClass.BATTERY,
        native_unit_of_measurement=PERCENTAGE,
        state_class=SensorStateClass.MEASUREMENT,
        entity_category=EntityCategory.DIAGNOSTIC,
        value_fn=lambda reading: reading.battery,
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: TP920ConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up the sensors."""
    coordinator = entry.runtime_data
    names = probe_names(entry.options.get(CONF_PROBE_ROLES, DEFAULT_PROBE_ROLES))
    probe_name = {"probe_1": names[0], "probe_2": names[1]}
    entities: list[TP920Sensor] = [
        TP920Sensor(coordinator, description, probe_name.get(description.key))
        for description in SENSORS
    ]
    probe_sensors = [d for d in SENSORS if d.key in probe_name]
    for grill in coordinator.grills:
        for description in probe_sensors:
            entities.append(
                TP920GrillSensor(
                    coordinator,
                    description,
                    f"{grill} {probe_name[description.key]}",
                    grill,
                )
            )
    async_add_entities(entities)


class TP920Sensor(TP920Entity, SensorEntity):
    """A probe temperature or battery sensor."""

    entity_description: TP920SensorDescription

    def __init__(
        self,
        coordinator: TP920Coordinator,
        description: TP920SensorDescription,
        name: str | None = None,
    ) -> None:
        super().__init__(coordinator, description.key)
        self.entity_description = description
        if name is not None:
            # The name follows the probe-role option; unique IDs stay per probe.
            self._attr_name = name

    @property
    def native_value(self) -> float | int | None:
        reading = self.coordinator.data
        if reading is None:
            return None
        return self.entity_description.value_fn(reading)


class TP920GrillSensor(TP920Sensor):
    """A probe reading that only exists while its grill is the selected one.

    Each grill gets its own entities, so Home Assistant's history and long-term
    statistics for "Smoker Meat" never mix with the other grills. While another
    grill is selected the sensor is unavailable, which leaves a clean gap.
    """

    def __init__(
        self,
        coordinator: TP920Coordinator,
        description: TP920SensorDescription,
        name: str,
        grill: str,
    ) -> None:
        super().__init__(coordinator, description, name)
        self._grill = grill
        self._attr_unique_id = (
            f"{coordinator.address}_grill_{grill_slug(grill)}_{description.key}"
        )

    @property
    def available(self) -> bool:
        return self.coordinator.connected and self.coordinator.selected_grill == self._grill
