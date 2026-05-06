# py-nissan-leaf-obd-ble

Python hardware API for Nissan Leaf OBD-II over BLE dongles.

This library encapsulates the low-level BLE, ELM327 and CAN protocol handling
used by the Home Assistant `nissan_leaf_obd_ble` integration, and exposes a
simple async API for querying vehicle data from a `BLEDevice`.

It has **no Home Assistant dependency** and can be used in other Python
applications that talk to the same BLE OBD dongle.

## Installation

Once published on PyPI:

```bash
pip install py-nissan-leaf-obd-ble
```

## Quickstart

```python
import asyncio
from bleak import BleakScanner

from py_nissan_leaf_obd_ble import NissanLeafObdBleApiClient


async def main() -> None:
    # Discover your OBDBLE device with bleak, or obtain a BLEDevice from elsewhere
    device = await BleakScanner.find_device_by_address("AA:BB:CC:DD:EE:FF", timeout=10.0)
    if device is None:
        raise RuntimeError("Could not find OBDBLE device")

    client = NissanLeafObdBleApiClient(device)
    data = await client.async_get_data()
    print(data)


if __name__ == "__main__":
    asyncio.run(main())
```

## Configurable options

`async_get_data(options=None)` accepts an optional `options` dict. All keys are optional; omit any to use the library default.

| Key | Default | Description |
|-----|---------|-------------|
| `vehicle_type` | `"ze1"` | Vehicle model variant. One of `"ze0"`, `"aze0_24kwh"`, `"aze0_30kwh"`, `"ze1"`. |
| `service_uuid` | LeLink default | BLE GATT service UUID. |
| `characteristic_uuid_read` | LeLink default | BLE GATT read characteristic UUID. |
| `characteristic_uuid_write` | LeLink default | BLE GATT write characteristic UUID. |

### BLE UUIDs

The default GATT service and characteristic UUIDs match the LeLink OBD BLE dongle. When used with the Home Assistant integration, these UUIDs are configurable per device in the UI.

## Development

Tests run inside a Docker container so there are no host Python version or
dependency requirements beyond Docker and `make`.

### Workflow

```bash
# Build image and start the background dev container (once per session)
make up

# Run the full test suite
make test

# Run a specific test file or directory
make test ARGS="tests/decoders/test_can_response.py"

# Run tests matching a keyword
make test ARGS="-k test_decoder"

# Run tests with coverage report
make test-cov

# Open an interactive shell inside the container
make cli

# Stop the background container
make down

# Remove the container and locally-built image
make clean
```

### How it works

The [Dockerfile](Dockerfile) installs `pytest`/`pytest-cov` and the package
itself into a `python:3.11-slim` image, caching the dependency layer
separately from the source so rebuilds are fast.

[docker-compose.yml](docker-compose.yml) mounts the project root at `/app`
inside the running container, so edits on the host are reflected immediately
without a rebuild. `make test` and `make cli` exec into that long-running
container rather than starting a fresh one each time.

## Custom commands

`async_get_data()` accepts two optional parameters for adapting to different Leaf generations or adding new PIDs without modifying this package:

- **`extra_commands`** — a `dict[str, OBDCommand]` that is merged with the default `leaf_commands`. Keys matching existing commands replace them; new keys are appended.
- **`disabled_commands`** — a `set[str]` of command names to skip entirely.

```python
from py_nissan_leaf_obd_ble import NissanLeafObdBleApiClient
from py_nissan_leaf_obd_ble.OBDCommand import OBDCommand

def my_decoder(messages):
    d = messages[0].data
    return {"ambient_temp": (d[3] - 40) * 0.5}

custom = {
    "ambient_temp": OBDCommand(
        "ambient_temp", "Ambient temperature", b"0322115e", 4, my_decoder, header=b"797"
    )
}

data = await client.async_get_data(extra_commands=custom, disabled_commands={"unknown"})
```

When called from the Home Assistant integration, `extra_commands` and `disabled_commands` are populated automatically from the user's `overrides.yaml`; see the [integration README](https://github.com/pbutterworth/nissan-leaf-obd-ble) for details.

## License

This package includes code derived from **python-OBD (a derivative of pyOBD)**,
licensed under the GNU General Public License, version 2 or later.

See `LICENSE` for full terms.

