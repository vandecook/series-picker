"""Every flow error can be recovered from (quality scale: config-flow-test-coverage).

Each test shows an error, fixes the input and finishes the flow: the user flow
creates the entry, reconfigure aborts with `reconfigure_successful`, the
options flow saves. Reauth recovery is covered in test_config_flow.py.
"""

from __future__ import annotations

from unittest.mock import AsyncMock, patch

from homeassistant import config_entries
from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResultType
import pytest
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.series_picker.backends import (
    BackendAuthError,
    BackendConnectionError,
    BackendNotFoundError,
)
from custom_components.series_picker.config_flow import (
    _clean_data_format,
    _clean_selection,
)
from custom_components.series_picker.const import DOMAIN

VALIDATE = "custom_components.series_picker.backends.v2.InfluxDB2Backend.validate"
SETUP = "custom_components.series_picker.async_setup_entry"
UNIQUE_ID = "v2|http://influx.test:8086|home|ha"

CONNECTION = {
    "url": "http://influx.test:8086",
    "organization": "home",
    "bucket": "ha",
    "token": "secret-token",
    "verify_ssl": True,
}
SELECTION = {
    "label_change": ["influx"],
    "label_heartbeat": ["influx_heartbeat"],
    "heartbeat_interval": 15,
    "inherit_labels": True,
    "startup_snapshot": "now",
}
CONNECTION_ERRORS = [
    (BackendAuthError("401"), "invalid_auth"),
    (BackendNotFoundError("404"), "not_found"),
    (BackendConnectionError("down"), "cannot_connect"),
]


async def _start_user_flow(hass: HomeAssistant) -> str:
    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": config_entries.SOURCE_USER}
    )
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], {"backend": "v2"}
    )
    assert result["step_id"] == "connection"
    return result["flow_id"]


async def _finish_user_flow(hass: HomeAssistant, flow_id: str, result) -> None:
    """From the selection step to the created entry."""
    if result["step_id"] == "selection":
        result = await hass.config_entries.flow.async_configure(flow_id, SELECTION)
    assert result["step_id"] == "data_format"
    with patch(SETUP, return_value=True):
        result = await hass.config_entries.flow.async_configure(flow_id, {})
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert result["result"].unique_id == UNIQUE_ID


@pytest.mark.parametrize(("error", "key"), CONNECTION_ERRORS)
async def test_user_connection_error_recovers(hass: HomeAssistant, error, key) -> None:
    """After a failed connection check, a working one finishes the flow."""
    flow_id = await _start_user_flow(hass)
    with patch(VALIDATE, AsyncMock(side_effect=error)):
        result = await hass.config_entries.flow.async_configure(flow_id, CONNECTION)
    assert result["errors"] == {"base": key}

    with patch(VALIDATE, AsyncMock()):
        result = await hass.config_entries.flow.async_configure(flow_id, CONNECTION)
    await _finish_user_flow(hass, flow_id, result)


@pytest.mark.parametrize(
    ("user_input", "key"),
    [
        ({}, "no_label"),
        ({"label_change": ["a"], "label_heartbeat": ["a"]}, "same_label"),
    ],
)
async def test_user_selection_error_recovers(
    hass: HomeAssistant, user_input, key
) -> None:
    """After an invalid label choice, a valid one finishes the flow."""
    flow_id = await _start_user_flow(hass)
    with patch(VALIDATE, AsyncMock()):
        await hass.config_entries.flow.async_configure(flow_id, CONNECTION)
    result = await hass.config_entries.flow.async_configure(
        flow_id, {"heartbeat_interval": 15, "inherit_labels": True, **user_input}
    )
    assert result["errors"] == {"base": key}

    result = await hass.config_entries.flow.async_configure(flow_id, SELECTION)
    await _finish_user_flow(hass, flow_id, result)


@pytest.mark.parametrize(
    ("user_input", "field", "key"),
    [
        ({"tags": "no_equals_sign"}, "tags", "invalid_tags"),
        (
            {"component_config": {"sensor.a": {"unknown": 1}}},
            "component_config",
            "invalid_component_config",
        ),
    ],
)
async def test_user_data_format_error_recovers(
    hass: HomeAssistant, user_input, field, key
) -> None:
    """After invalid data format input, valid input creates the entry."""
    flow_id = await _start_user_flow(hass)
    with patch(VALIDATE, AsyncMock()):
        await hass.config_entries.flow.async_configure(flow_id, CONNECTION)
    result = await hass.config_entries.flow.async_configure(flow_id, SELECTION)
    result = await hass.config_entries.flow.async_configure(flow_id, user_input)
    assert result["errors"] == {field: key}

    await _finish_user_flow(hass, flow_id, result)


def _entry(hass: HomeAssistant, **options) -> MockConfigEntry:
    entry = MockConfigEntry(
        domain=DOMAIN,
        title="ha (influx.test:8086)",
        unique_id=UNIQUE_ID,
        data={"backend": "v2", **CONNECTION},
        options={**SELECTION, **options},
    )
    entry.add_to_hass(hass)
    return entry


@pytest.mark.parametrize(("error", "key"), CONNECTION_ERRORS)
async def test_reconfigure_error_recovers(hass: HomeAssistant, error, key) -> None:
    """After a failed check, a working connection is saved."""
    entry = _entry(hass)
    result = await entry.start_reconfigure_flow(hass)
    with patch(VALIDATE, AsyncMock(side_effect=error)):
        result = await hass.config_entries.flow.async_configure(
            result["flow_id"], {**CONNECTION, "token": "wrong"}
        )
    assert result["errors"] == {"base": key}

    with patch(VALIDATE, AsyncMock()), patch(SETUP, return_value=True):
        result = await hass.config_entries.flow.async_configure(
            result["flow_id"], {**CONNECTION, "token": "right"}
        )
    assert result["type"] is FlowResultType.ABORT
    assert result["reason"] == "reconfigure_successful"
    assert entry.data["token"] == "right"


async def _open_options(hass: HomeAssistant, entry: MockConfigEntry, step: str):
    result = await hass.config_entries.options.async_init(entry.entry_id)
    return await hass.config_entries.options.async_configure(
        result["flow_id"], {"next_step_id": step}
    )


@pytest.mark.parametrize(
    ("user_input", "key"),
    [
        ({}, "no_label"),
        ({"label_change": ["a"], "label_heartbeat": ["a"]}, "same_label"),
    ],
)
async def test_options_selection_error_recovers(
    hass: HomeAssistant, user_input, key
) -> None:
    """After an invalid label choice in the options, a valid one is saved."""
    entry = _entry(hass)
    result = await _open_options(hass, entry, "selection")
    result = await hass.config_entries.options.async_configure(
        result["flow_id"],
        {"heartbeat_interval": 15, "inherit_labels": True, **user_input},
    )
    assert result["errors"] == {"base": key}

    new = {**SELECTION, "label_change": ["other"]}
    with patch(SETUP, return_value=True):
        result = await hass.config_entries.options.async_configure(
            result["flow_id"], new
        )
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert entry.options["label_change"] == ["other"]


async def test_options_data_format_error_recovers(hass: HomeAssistant) -> None:
    """After invalid tags in the options, valid tags are saved."""
    entry = _entry(hass)
    result = await _open_options(hass, entry, "data_format")
    result = await hass.config_entries.options.async_configure(
        result["flow_id"], {"tags": "no_equals_sign"}
    )
    assert result["errors"] == {"tags": "invalid_tags"}

    with patch(SETUP, return_value=True):
        result = await hass.config_entries.options.async_configure(
            result["flow_id"], {"tags": "source=HA"}
        )
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert entry.options["tags"] == {"source": "HA"}


async def test_options_manual_in_both_recovers(hass: HomeAssistant) -> None:
    """After listing an entity twice, one list per entity is saved."""
    entry = _entry(hass)
    result = await _open_options(hass, entry, "manual")
    result = await hass.config_entries.options.async_configure(
        result["flow_id"],
        {"manual_change": ["sensor.a"], "manual_heartbeat": ["sensor.a"]},
    )
    assert result["errors"] == {"base": "manual_in_both"}

    with patch(SETUP, return_value=True):
        result = await hass.config_entries.options.async_configure(
            result["flow_id"], {"manual_change": ["sensor.a"]}
        )
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert entry.options["manual_change"] == ["sensor.a"]


async def test_options_nothing_selected_recovers(hass: HomeAssistant) -> None:
    """Without labels an empty manual list is refused; one entry is saved."""
    entry = _entry(hass, label_change=[], label_heartbeat=[])
    result = await _open_options(hass, entry, "manual")
    result = await hass.config_entries.options.async_configure(result["flow_id"], {})
    assert result["errors"] == {"base": "nothing_selected"}

    with patch(SETUP, return_value=True):
        result = await hass.config_entries.options.async_configure(
            result["flow_id"], {"manual_heartbeat": ["sensor.b"]}
        )
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert entry.options["manual_heartbeat"] == ["sensor.b"]


def test_unknown_measurement_attr_is_refused() -> None:
    """The selector limits the choice; the helper still rejects other values."""
    _, errors = _clean_data_format({"measurement_attr": "bogus"})
    assert errors == {"measurement_attr": "invalid_measurement_attr"}


def test_unknown_startup_snapshot_is_refused() -> None:
    """The selector limits the choice; the helper still rejects other values."""
    _, errors = _clean_selection({**SELECTION, "startup_snapshot": "bogus"})
    assert errors == {"startup_snapshot": "invalid_startup_snapshot"}
