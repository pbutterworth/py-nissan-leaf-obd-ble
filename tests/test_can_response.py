"""Integration tests: decode raw ELM327/CAN responses via the command infrastructure.

Each test case provides:
- vehicle_type: "aze0_24kwh", "aze0_30kwh", "ze0", or "ze1"
- command_name: key in the relevant leaf_commands_* dict
- raw_response: the raw string returned by the ELM327 adapter
- expected: the expected dict returned by the decoder

The helper parse_elm_response() splits the ELM327 string into lines and runs
them through ISO 15765-4 11-bit CAN protocol parsing, exactly as the library
does at runtime.
"""

import pytest

from py_nissan_leaf_obd_ble.commands import (
    leaf_commands_aze0_24kwh,
    leaf_commands_aze0_30kwh,
    leaf_commands_ze0,
    leaf_commands_ze1,
)
from py_nissan_leaf_obd_ble.protocols.protocol_can import ISO_15765_4_11bit_500k

_VEHICLE_COMMANDS = {
    "ze0": leaf_commands_ze0,
    "aze0_24kwh": leaf_commands_aze0_24kwh,
    "aze0_30kwh": leaf_commands_aze0_30kwh,
    "ze1": leaf_commands_ze1,
}

_protocol = ISO_15765_4_11bit_500k()


def parse_elm_response(raw_response: str):
    """Parse raw response data, to be able to use logs for tests."""
    lines = [
        line
        for line in raw_response.split("\r")
        if line and line != ">"
    ]
    return [msg for msg in _protocol(lines) if msg.parsed()]


# ---------------------------------------------------------------------------
# Test data
#
# Each entry: (vehicle_type, command_name, raw_response, expected_result)
#
# Raw response can be added from the debug log.
# ---------------------------------------------------------------------------

DECODER_TEST_CASES = [
    # power_switch (AZE0 24kWh)
    pytest.param(
        "aze0_24kwh",
        "power_switch",
        "79A0562130480BC0000\r\r>",
        {"power_switch": True},
        id="aze0_24kwh/power_switch",
    ),

    # gear_position (AZE0 24kWh)
    pytest.param(
        "aze0_24kwh",
        "gear_position",
        "79A0462115601000000\r\r>",
        {"gear_position": "Park"},
        id="aze0_24kwh/gear_position",
    ),

    # bat_12v_voltage (AZE0 24kWh)
    pytest.param(
        "aze0_24kwh",
        "bat_12v_voltage",
        "79A04621103B5000000\r\r>",
        {"bat_12v_voltage": pytest.approx(14.48)},
        id="aze0_24kwh/bat_12v_voltage",
    ),

    # bat_12v_current (AZE0 24kWh)
    pytest.param(
        "aze0_24kwh",
        "bat_12v_current",
        "79A0562118302C60000\r\r>",
        {"bat_12v_current": pytest.approx(2.7734375)},
        id="aze0_24kwh/bat_12v_current",
    ),

    # quick_charges (AZE0 24kWh)
    pytest.param(
        "aze0_24kwh",
        "quick_charges",
        "79A0562120300160000\r\r>",
        {"quick_charges": 22},
        id="aze0_24kwh/quick_charges",
    ),

    # l1_l2_charges (AZE0 24kWh)
    pytest.param(
        "aze0_24kwh",
        "l1_l2_charges",
        "79A0562120506720000\r\r>",
        {"l1_l2_charges": 1650},
        id="aze0_24kwh/l1_l2_charges",
    ),

    # ambient_temp (AZE0 24kWh)
    pytest.param(
        "aze0_24kwh",
        "ambient_temp",
        "79A0462115D5E000000\r\r>",
        {"ambient_temp": pytest.approx(7.0)},
        id="aze0_24kwh/ambient_temp",
    ),

    # estimated_ac_power (AZE0 24kWh)
    pytest.param(
        "aze0_24kwh",
        "estimated_ac_power",
        "79A0462126100000000\r\r>",
        {"estimated_ac_power": 0},
        id="aze0_24kwh/estimated_ac_power",
    ),

    # estimated_ptc_power (AZE0 24kWh)
    pytest.param(
        "aze0_24kwh",
        "estimated_ptc_power",
        "79A0462126204000000\r\r>",
        {"estimated_ptc_power": 1000},
        id="aze0_24kwh/estimated_ptc_power",
    ),

    # aux_power (AZE0 24kWh)
    pytest.param(
        "aze0_24kwh",
        "aux_power",
        "79A0462115203000000\r\r>",
        {"aux_power": 300},
        id="aze0_24kwh/aux_power",
    ),

    # ac_power (AZE0 24kWh)
    pytest.param(
        "aze0_24kwh",
        "ac_power",
        "79A0462115104000000\r\r>",
        {"ac_power": 1000},
        id="aze0_24kwh/ac_power",
    ),

    # plug_state (AZE0 24kWh)
    pytest.param(
        "aze0_24kwh",
        "plug_state",
        "79A0462123402000000\r\r>",
        {"plug_state": "Plugged"},
        id="aze0_24kwh/plug_state",
    ),

    # charge_mode (AZE0 24kWh)
    pytest.param(
        "aze0_24kwh",
        "charge_mode",
        "79A0462114E02000000\r\r>",
        {"charge_mode": "L2 charging"},
        id="aze0_24kwh/charge_mode",
    ),

    # rpm (AZE0 24kWh)
    pytest.param(
        "aze0_24kwh",
        "rpm",
        "79A0562125500000000\r\r>",
        {"rpm": 0},
        id="aze0_24kwh/rpm",
    ),

    # obc_out_power (AZE0 24kWh)
    pytest.param(
        "aze0_24kwh",
        "obc_out_power",
        "79A05621236001D0000\r\r>",
        {"obc_out_power": 2900},
        id="aze0_24kwh/obc_out_power",
    ),

    # lbc (AZE0 24kWh)
    pytest.param(
        "aze0_24kwh",
        "lbc",
        '7BB10296101FFFFC71D\r7BB21028BFFFFDF2FFF\r7BB22FFFFFF08D82AF8\r7BB2391603849038700\r7BB245C16FE000686FC\r7BB25000750F2800005\r\r>',
        {
            "hv_battery_voltage": pytest.approx(372.16),
            "hv_battery_health": pytest.approx(58.86),
            "state_of_charge": pytest.approx(42.7772),
            "hv_battery_Ah": pytest.approx(47.9474),
            "hv_battery_current_1": pytest.approx(-14.2216796875),
            "hv_battery_current_2": pytest.approx(-8.2041015625),
        },
        id="aze0_24kwh/lbc",
    ),
]


class TestCanResponseDecoding:
    @pytest.mark.parametrize(
        "vehicle_type, command_name, raw_response, expected",
        DECODER_TEST_CASES,
    )
    def test_decoder(
        self,
        vehicle_type: str,
        command_name: str,
        raw_response: str,
        expected: dict,
    ):
        command = _VEHICLE_COMMANDS[vehicle_type][command_name]
        messages = parse_elm_response(raw_response)

        assert messages, (
            f"No messages parsed from response for {vehicle_type}/{command_name}. "
            f"Check that the raw_response hex is valid."
        )

        result = command.decode(messages)

        assert result == expected
