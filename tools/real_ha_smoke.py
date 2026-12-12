"""Real Home Assistant smoke check; run in an isolated container only.

Mount custom_components at /config/custom_components read-only, install
manifest dependencies, and use a fresh ephemeral /config. Do not point
this script at a household configuration. No device entries are added.
"""
from __future__ import annotations

import asyncio
import importlib
import json
import logging
from pathlib import Path
import sys

from homeassistant import bootstrap, loader
from homeassistant.const import __version__
from homeassistant.core import HomeAssistant
from homeassistant.setup import async_setup_component


async def main() -> None:
    config_dir = Path("/config")
    sys.path.insert(0, str(config_dir))
    manifest = json.loads(
        (config_dir / "custom_components/govee_connect/manifest.json").read_text()
    )
    from homeassistant.components.bluetooth.match import _local_name_to_index_key

    names = [m["local_name"] for m in manifest["bluetooth"] if "local_name" in m]
    for pattern in names:
        _local_name_to_index_key(pattern)
    print(f"HA {__version__}: {len(names)} Bluetooth name matchers accepted", flush=True)

    for name in ("config_flow", "light", "switch", "number", "select",
                 "sensor", "binary_sensor", "event", "diagnostics"):
        importlib.import_module(f"custom_components.govee_connect.{name}")
    print("Real HA platform imports passed (no HA stubs)", flush=True)

    hass = HomeAssistant(str(config_dir))
    hass.config.skip_pip = True  # Dependencies must be provided by the test image.
    loader.async_setup(hass)
    try:
        core = await asyncio.wait_for(
            bootstrap.async_from_config_dict(
                {"homeassistant": {"time_zone": "America/St_Johns"}}, hass
            ), timeout=60,
        )
        assert core is not None, "HA base bootstrap failed"
        loaded = await asyncio.wait_for(
            async_setup_component(hass, "govee_connect", {}), timeout=60
        )
        assert loaded and "govee_connect" in hass.config.components
        print("Real HA Govee Connect component setup passed", flush=True)

        from custom_components.govee_connect.config_flow import GoveeConfigFlow

        flow = GoveeConfigFlow()
        flow.hass = hass
        flow.context = {"source": "user"}
        form = await flow.async_step_user(None)
        assert form["step_id"] == "user"
        for route in ("ble", "lan", "matter", "cloud"):
            assert form["data_schema"]({"transport": route})["transport"] == route
        print("Real config-flow menu and four transport choices passed", flush=True)
    finally:
        await hass.async_stop()


if __name__ == "__main__":
    logging.basicConfig(level=logging.ERROR)
    asyncio.run(main())
