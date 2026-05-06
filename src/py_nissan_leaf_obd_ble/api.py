"""API for nissan leaf obd ble."""

# import asyncio
import logging

from bleak.backends.device import BLEDevice

from .commands import leaf_commands_aze0_24kwh, leaf_commands_aze0_30kwh, leaf_commands_ze0, leaf_commands_ze1
from .obd import OBD

_LOGGER: logging.Logger = logging.getLogger(__package__)

_VEHICLE_COMMANDS = {
    "ze0": leaf_commands_ze0,
    "aze0_24kwh": leaf_commands_aze0_24kwh,
    "aze0_30kwh": leaf_commands_aze0_30kwh,
    "ze1": leaf_commands_ze1,
}


class NissanLeafObdBleApiClient:
    """API for connecting to the Nissan Leaf OBD BLE dongle."""

    def __init__(
        self,
        ble_device: BLEDevice,
    ) -> None:
        """Initialise."""
        self._ble_device = ble_device

    async def async_get_data(
        self,
        options=None,
        extra_commands: dict | None = None,
        disabled_commands: set[str] | None = None,
    ) -> dict | None:
        """Get data from the API."""

        if self._ble_device is None:
            return {}

        opts = options or {}
        service_uuid = opts.get("service_uuid")
        characteristic_uuid_read = opts.get("characteristic_uuid_read")
        characteristic_uuid_write = opts.get("characteristic_uuid_write")
        vehicle_type = opts.get("vehicle_type", "ze1")
        commands = _VEHICLE_COMMANDS.get(vehicle_type, leaf_commands_ze1)

        api = await OBD.create(
            self._ble_device,
            protocol="6",
            service_uuid=service_uuid,
            characteristic_uuid_read=characteristic_uuid_read,
            characteristic_uuid_write=characteristic_uuid_write,
        )

        if api is None:
            return None

        try:
            commands = dict(leaf_commands)
            if extra_commands:
                commands.update(extra_commands)
            if disabled_commands:
                for name in disabled_commands:
                    commands.pop(name, None)
            data = {}
            for command in commands.values():
                response = await api.query(command, force=True)
                # the first command is the Mystery command. If this doesn't have a response, then none of the other will
                if command.name == "unknown" and len(response.messages) == 0:
                    break
                if response.value is not None:
                    data.update(response.value)  # send the command, and parse the response
            _LOGGER.debug("Returning data: %s", data)
            return data
        finally:
            await api.close()

