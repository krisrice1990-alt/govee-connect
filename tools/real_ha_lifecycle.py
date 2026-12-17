"""Expanded real-HA lifecycle matrix; disposable container ONLY.

Extends the 2026-12-13 isolated LAN lifecycle check (legacy v7 LAN
entry -> migrate/options/reload/unload/setup/remove, marker
ISOLATED_LAN_LIFECYCLE PASS) with the handoff section 7A rows that
can run without hardware/account/radio:

Assertive rows (failure = nonzero exit):
  L1 legacy v7 manual LAN entry migrates to v8, loads unreachable,
     entity/unique IDs stable across options save, reload, unload,
     re-setup; remove needs no restart.
  L2 fingerprint capture: a fake LAN device object (transport
     boundary fake, HA core/registry/entry real) bound through the
     production coordinator._bind persists lan_device_id into the
     entry, entity/unique IDs unchanged, and a later wrong-device
     bind is refused.
  L3 options cancel (abort) and invalid preference value leave
     stored options unchanged.
  L4 a second current-version (v8) LAN entry coexists with distinct
     entity IDs; removing one leaves the other loaded.

Probe rows (recorded, not asserted -- behaviour depends on HA
retry/auth machinery and no real account/radio exists here):
  P1 cloud entry with a fake API key, network none: record entry
     state after bounded setup; must not create entities.
  P2 BLE entry for a known model with no advertisement: record
     entry state after bounded setup.

Not covered here (needs fake cloud endpoint / BLE fixture / real
hardware): cloud/local link-unlink through the flow manager with a
loaded cloud coordinator, BLE pairing/proxy, command-path zero-write
observation, unload refusal.  Those stay documented gaps in
docs/REAL_HA_VALIDATION.md; offline coverage is in
tests/test_lifecycle_matrix.py.

Run like tools/real_ha_smoke.py: fresh ephemeral /config, no host
network, no radio/DBus mounts, manifest deps pre-supplied
(skip_pip=True), custom_components mounted read-only at
/config/custom_components, PYTHONPATH for extra deps:

  docker run --rm --network none --cap-drop ALL \
    --security-opt no-new-privileges --tmpfs /config --tmpfs /tmp \
    -v /abs/checkout:/work:ro \
    -v /abs/checkout/custom_components:/config/custom_components:ro \
    -v /abs/deps:/deps:ro -e PYTHONPATH=/deps \
    --entrypoint python ghcr.io/home-assistant/home-assistant:2026.12.0 \
    /work/tools/real_ha_lifecycle.py

Status at addition (2026-12-13): NOT yet run -- the authoring
environment had no HA core and no Docker.  L1 reproduces the
previously proven sequence; L2-L4/P1-P2 are new and unproven until
a container run records their markers.
"""
from __future__ import annotations

import asyncio
import json
import logging
import sys
from types import MappingProxyType, SimpleNamespace

sys.path[:0] = ["/config", "/deps"]
from homeassistant import bootstrap, loader  # noqa: E402
from homeassistant.config_entries import ConfigEntry  # noqa: E402
from homeassistant.core import HomeAssistant  # noqa: E402
from homeassistant.helpers import entity_registry as er  # noqa: E402
from homeassistant.setup import async_setup_component  # noqa: E402

FAILURES: list[str] = []


def check(row: str, condition: bool, detail: str = "") -> None:
    print(f"{row} {'PASS' if condition else 'FAIL'} {detail}", flush=True)
    if not condition:
        FAILURES.append(row)


def snapshot(hass, entry):
    registry = er.async_get(hass)
    return sorted(
        (e.entity_id, e.unique_id)
        for e in er.async_entries_for_config_entry(registry, entry.entry_id)
    )


def make_entry(*, version, title, unique_id, data, options):
    return ConfigEntry(
        version=version, minor_version=1, domain="govee_connect",
        title=title, source="user", unique_id=unique_id,
        data=data, options=options,
        discovery_keys=MappingProxyType({}), subentries_data=None)


async def main() -> int:
    hass = HomeAssistant("/config")
    hass.config.skip_pip = True
    loader.async_setup(hass)
    try:
        await asyncio.wait_for(bootstrap.async_from_config_dict(
            {"homeassistant": {"time_zone": "America/St_Johns"}}, hass), 60)
        assert await async_setup_component(hass, "govee_connect", {})
        await asyncio.wait_for(hass.async_start(), 30)
        print("HA_RUNNING_STATE", str(hass.state), flush=True)

        # ---- L1: legacy v7 manual LAN lifecycle (proven sequence) ----
        entry = make_entry(
            version=7, title="Isolated legacy LAN fixture",
            unique_id="lan_192_0_2_10",
            data={"lan_ip": "192.0.2.10", "lan_sku": "H6008",
                  "lan_device_id": ""},
            options={"connection_preference": "local_only"})
        await asyncio.wait_for(hass.config_entries.async_add(entry), 45)
        await hass.async_block_till_done()
        check("L1_MIGRATE", entry.version == 8
              and entry.state.value == "loaded",
              f"version={entry.version} state={entry.state.value}")
        before = snapshot(hass, entry)
        print("ENTITIES_BEFORE", json.dumps(before), flush=True)
        check("L1_ENTITIES", bool(before))

        # ---- L3a: options cancel leaves options unchanged ----
        flow = await hass.config_entries.options.async_init(entry.entry_id)
        hass.config_entries.options.async_abort(flow["flow_id"])
        await hass.async_block_till_done()
        check("L3_OPTIONS_CANCEL",
              entry.options.get("connection_preference") == "local_only")

        # ---- L3b: invalid preference is not stored ----
        flow = await hass.config_entries.options.async_init(entry.entry_id)
        try:
            result = await hass.config_entries.options.async_configure(
                flow["flow_id"], {"connection_preference": "nonsense"})
            print("L3_INVALID_RESULT", result.get("type"),
                  result.get("errors"), flush=True)
        except Exception as err:  # schema rejection surfacing as raise
            print("L3_INVALID_RAISED", type(err).__name__, flush=True)
            hass.config_entries.options.async_abort(flow["flow_id"])
        await hass.async_block_till_done()
        check("L3_OPTIONS_INVALID",
              entry.options.get("connection_preference") == "local_only")

        # ---- L1 options save + reload/unload/re-setup ----
        flow = await hass.config_entries.options.async_init(entry.entry_id)
        result = await hass.config_entries.options.async_configure(
            flow["flow_id"], {"connection_preference": "cloud_only"})
        await hass.async_block_till_done()
        check("L1_OPTIONS_SAVE",
              entry.options.get("connection_preference") == "cloud_only"
              and snapshot(hass, entry) == before)
        check("L1_RELOAD",
              bool(await hass.config_entries.async_reload(entry.entry_id)))
        await hass.async_block_till_done()
        check("L1_RELOAD_IDS", snapshot(hass, entry) == before)

        # ---- L2: fingerprint capture through production _bind ----
        coordinator = entry.runtime_data
        # transport=None: the public GoveeDevice.transport field the
        # production LAN sender reads (controller._send_message);
        # omitting it crashed the original script at L2 (v0.7.4
        # review).  None = no live transport in this fixture; the
        # sender/status-query path itself is not mocked.
        fake_device = SimpleNamespace(
            fingerprint="AABBCCDDEEFF", sku="H6008", ip="192.0.2.10",
            transport=None,
            set_update_callback=lambda cb: None)
        bound = coordinator._bind(fake_device)
        await hass.async_block_till_done()
        check("L2_FINGERPRINT_CAPTURE",
              bool(bound)
              and entry.data.get("lan_device_id") == "AABBCCDDEEFF"
              and snapshot(hass, entry) == before,
              f"lan_device_id={entry.data.get('lan_device_id')!r}")
        wrong = SimpleNamespace(
            fingerprint="112233445566", sku="H6008", ip="192.0.2.10",
            transport=None,
            set_update_callback=lambda cb: None)
        check("L2_WRONG_DEVICE_REFUSED", coordinator._bind(wrong) is False)

        check("L1_UNLOAD",
              bool(await hass.config_entries.async_unload(entry.entry_id))
              and entry.state.value == "not_loaded")
        check("L1_RE_SETUP",
              bool(await hass.config_entries.async_setup(entry.entry_id)))
        await hass.async_block_till_done()
        check("L1_RE_SETUP_IDS", snapshot(hass, entry) == before
              and entry.data.get("lan_device_id") == "AABBCCDDEEFF")

        # ---- L4: second current-version LAN entry coexists ----
        entry2 = make_entry(
            version=8, title="Second LAN fixture",
            unique_id="lan_192_0_2_11",
            data={"lan_ip": "192.0.2.11", "lan_sku": "H6008",
                  "lan_device_id": ""},
            options={"connection_preference": "automatic"})
        await asyncio.wait_for(hass.config_entries.async_add(entry2), 45)
        await hass.async_block_till_done()
        ids1 = {uid for _eid, uid in snapshot(hass, entry)}
        ids2 = {uid for _eid, uid in snapshot(hass, entry2)}
        check("L4_SECOND_ENTRY",
              entry2.state.value == "loaded" and bool(ids2)
              and not (ids1 & ids2),
              f"state={entry2.state.value}")
        removed = await hass.config_entries.async_remove(entry.entry_id)
        await hass.async_block_till_done()
        check("L4_REMOVE_ONE",
              removed.get("require_restart") is False
              and hass.config_entries.async_get_entry(entry.entry_id) is None
              and entry2.state.value == "loaded")
        await hass.config_entries.async_remove(entry2.entry_id)
        await hass.async_block_till_done()

        # ---- P1: cloud entry, fake key, no network (probe) ----
        cloud = make_entry(
            version=8, title="Probe cloud", unique_id="cloud-probe",
            data={"transport": "cloud", "api_key": "fake-key-for-probe"},
            options={"connection_preference": "automatic"})
        try:
            await asyncio.wait_for(
                hass.config_entries.async_add(cloud), 45)
        except Exception as err:
            print("P1_CLOUD_ADD_RAISED", type(err).__name__, flush=True)
        await hass.async_block_till_done()
        print("P1_CLOUD_STATE", cloud.state.value,
              "entities", json.dumps(snapshot(hass, cloud)), flush=True)
        check("P1_CLOUD_NO_ENTITIES", snapshot(hass, cloud) == [])
        if hass.config_entries.async_get_entry(cloud.entry_id) is not None:
            await hass.config_entries.async_remove(cloud.entry_id)
            await hass.async_block_till_done()

        # ---- P2: BLE entry, no advertisement (probe) ----
        ble = make_entry(
            version=8, title="Govee H617A",
            unique_id="AA:BB:CC:DD:EE:FF",
            data={"model": "H617A"},
            options={"connection_preference": "automatic"})
        try:
            await asyncio.wait_for(hass.config_entries.async_add(ble), 45)
        except Exception as err:
            print("P2_BLE_ADD_RAISED", type(err).__name__, flush=True)
        await hass.async_block_till_done()
        print("P2_BLE_STATE", ble.state.value,
              "entities", json.dumps(snapshot(hass, ble)), flush=True)
        if hass.config_entries.async_get_entry(ble.entry_id) is not None:
            await hass.config_entries.async_remove(ble.entry_id)
            await hass.async_block_till_done()

        print("LIFECYCLE_MATRIX",
              "PASS" if not FAILURES else f"FAIL {FAILURES}", flush=True)
        return 1 if FAILURES else 0
    finally:
        await hass.async_stop()


if __name__ == "__main__":
    logging.basicConfig(level=logging.ERROR)
    raise SystemExit(asyncio.run(main()))
