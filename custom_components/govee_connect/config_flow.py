"""Config flow for HA Govee LED BLE."""

from __future__ import annotations

import logging
import re
from typing import Any

from bleak import BleakError  # type: ignore[attr-defined]
from homeassistant.components import bluetooth
from homeassistant.components.bluetooth import BluetoothServiceInfo
from homeassistant.config_entries import (
    SOURCE_RECONFIGURE,
    ConfigEntry,
    ConfigFlow,
    ConfigFlowResult,
    OptionsFlowWithReload,
)
from homeassistant.const import CONF_ADDRESS
from homeassistant.core import callback

from .advertisement import plug_advertisement_match
from .ble_connection import async_validate_ble_connection
from .community_ports_protocol import (
    FAN_ENCRYPTED_MODELS,
    fan_advertised_address,
    fan_base_address,
)
from .const import (
    CONF_ALWAYS_INCLUDE_CUSTOM_EFFECTS,
    CONF_CONNECTION_MODE,
    CONF_EFFECT_CATEGORIES,
    CONF_EFFECT_FAMILIES,
    CONF_FADE,
    CONF_FADE_OFF,
    CONF_FADE_ON,
    CONF_H6102_APP_FIRMWARE,
    CONF_H6102_APP_HARDWARE,
    CONF_H6102_PACT,
    CONF_LAN_IP,
    CONF_LAN_SKU,
    CONF_API_KEY,
    CONF_AUTOMATIC_CLOUD_BACKUP,
    CONF_CLOUD_FALLBACK,
    CONF_CONNECTION_PREFERENCE,
    CONNECTION_PREFERENCE_AUTOMATIC,
    CONNECTION_PREFERENCE_CLOUD_ONLY,
    CONNECTION_PREFERENCE_LOCAL_ONLY,
    CONF_MODEL,
    CONF_SUPPRESS_BASIC_SWITCH,
    CONF_TRANSPORT,
    CLOUD_UNIQUE_ID,
    TRANSPORT_CLOUD,
    CONF_PREFIX_EFFECT_NAMES,
    CONF_REGISTER_EFFECT_STUDIO,
    CONF_SHOW_EXPERIMENTAL_FEEDBACK,
    CONNECTION_MODE_HOLD,
    CONNECTION_MODE_RELEASE,
    DEFAULT_FADE,
    DOMAIN,
    MODEL_PROFILES,
    APPLIANCE_MODELS,
    PLUG_MODELS,
    is_appliance_model,
    SupportQuality,
    default_effect_categories,
    model_from_ble_name,
    resolve_model,
    supported_effect_categories,
)
from .effect_setup import get_effect_backend
from .firmware_version import FirmwareVersion
from .gateway_protocol import GATEWAY_MODELS
from .plug_protocol import matter_routing_decision
from .h6102_protocol import H6102_PACTS
from .schema_compat import vol
from .sensor_family_protocol import sensor_gap_model_from_ble_name
from .sensor_protocol import PASSIVE_SENSOR_MODELS, sensor_model_from_ble_name
from .h5199_ble_protocol import MODELS as H5199_MODELS, model_from_ble_name as h5199_model_from_ble_name

_LOGGER = logging.getLogger(__name__)

_CONNECTION_PREFERENCE_LABELS = {
    CONNECTION_PREFERENCE_AUTOMATIC: "Automatic — local first (recommended); configured cloud is backup, no account needed for local",
    CONNECTION_PREFERENCE_LOCAL_ONLY: "Local only — cloud discovery at startup only, then no cloud control, polling or downloads",
    CONNECTION_PREFERENCE_CLOUD_ONLY: "Cloud only (advanced) — use cloud control explicitly (per-device settings below can override this for one device only)",
}

# Per-device labels: Cloud only / Local only here affect that one
# device only; every other device keeps its own setting.
_DEVICE_PREFERENCE_LABELS = {
    "default": "Use the cloud entry default above",
    CONNECTION_PREFERENCE_AUTOMATIC: "Automatic — local first for this device; configured cloud is backup",
    CONNECTION_PREFERENCE_LOCAL_ONLY: "Local only — no cloud control, polling or downloads for this device after startup discovery",
    CONNECTION_PREFERENCE_CLOUD_ONLY: "Cloud only (advanced) — cloud control for this device only; other devices keep their own setting",
}


def _local_entry_sku(entry: Any) -> str | None:
    data = getattr(entry, "data", {}) or {}
    for key in (CONF_LAN_SKU, CONF_MODEL):
        value = data.get(key)
        if isinstance(value, str) and value.strip():
            return value.strip().upper()
    return None


def _is_passive_sensor_entry(entry: Any) -> bool:
    data = getattr(entry, "data", {}) or {}
    model = data.get(CONF_MODEL)
    return isinstance(model, str) and sensor_model_from_ble_name(model) is not None


def _link_candidate_problem(
    entry: Any, device: Any
) -> str | None:
    """Why *entry* may not be linked to cloud *device*, or None (T7).

    Sensors are source-only and never controllable link targets; a
    different known SKU cannot be the same physical device; and a
    local entry whose verified identity differs from the cloud
    device id would silently never merge, so the mismatch is
    surfaced instead of saved.
    """
    from .routing import local_identity, normalize_identifier

    if _is_passive_sensor_entry(entry):
        return "sensor"
    local_sku = _local_entry_sku(entry)
    device_sku = getattr(device, "sku", None)
    if (
        local_sku
        and isinstance(device_sku, str)
        and device_sku
        and local_sku != device_sku.upper()
    ):
        return "sku_mismatch"
    identity = local_identity(
        getattr(entry, "unique_id", None), getattr(entry, "data", {}) or {}
    )
    if (
        identity is not None
        and identity.verified_id
        and normalize_identifier(identity.verified_id)
        != normalize_identifier(getattr(device, "device", ""))
    ):
        return "verified_mismatch"
    return None


def _cloud_device_option_fields(flow: Any) -> dict[Any, Any]:
    """Per-device preference + verified-link fields for the cloud entry.

    Devices come from the running cloud coordinator; if it is not
    loaded yet only the global fields are shown.  A link field lets
    the user confirm a local device is the same physical device as
    a cloud device (an explicit verified mapping) -- look-alike
    ids are never merged on their own.

    The link field is shown for *every* device, merged or not, so
    an existing association can always be reviewed and unlinked
    (T7/H10).  Candidates exclude passive sensors, different-SKU
    entries, verified-identity mismatches, and local entries
    already linked to another cloud device (one local device
    cannot merge with two cloud devices); the currently linked
    entry always stays selectable so it can be unlinked even if
    it would no longer qualify.

    Field keys are dynamic (``device_pref__<id>`` /
    ``device_link__<id>``), so each field carries its own
    ``description`` label.
    """
    from .routing import (
        DEVICE_PREFERENCES_OPTION,
        VERIFIED_LINKS_OPTION,
        device_option_field,
        normalize_identifier,
        parse_device_preferences,
        parse_verified_links,
    )

    coordinator = getattr(flow.config_entry, "runtime_data", None)
    devices = getattr(coordinator, "account_devices", None) or []
    merged_ids = set(getattr(coordinator, "merged_devices", {}) or {})
    preferences = parse_device_preferences(
        flow.config_entry.options.get(DEVICE_PREFERENCES_OPTION)
    )
    links = parse_verified_links(flow.config_entry.options.get(VERIFIED_LINKS_OPTION))
    local_entries = [
        entry
        for entry in flow.hass.config_entries.async_entries(DOMAIN)
        if entry.entry_id != flow.config_entry.entry_id
        and entry.unique_id
        and entry.data.get(CONF_TRANSPORT) != TRANSPORT_CLOUD
    ]
    # Local unique_ids already claimed by another cloud device.
    claimed: dict[str, str] = {}
    for cloud_key, local_unique_id in links.items():
        claimed[normalize_identifier(local_unique_id)] = cloud_key
    fields: dict[Any, Any] = {}
    for device in devices:
        key = normalize_identifier(device.device)
        current = preferences.get(key)
        fields[
            vol.Optional(
                device_option_field("pref", device.device),
                default=current.value if current else "default",
                description=f"{device.name} ({device.sku}) connection preference",
            )
        ] = vol.In(_DEVICE_PREFERENCE_LABELS)
        current_link = links.get(key, "")
        link_options = {"": "No link — do not merge with a local device"}
        for entry in local_entries:
            is_current = entry.unique_id == current_link
            if not is_current:
                if _link_candidate_problem(entry, device) is not None:
                    continue
                owner = claimed.get(normalize_identifier(entry.unique_id))
                if owner is not None and owner != key:
                    continue
            link_options[entry.unique_id] = (
                f"Same physical device as: {entry.title}"
                + (" (currently linked)" if is_current else "")
            )
        if len(link_options) > 1 or current_link:
            merged_note = (
                " (currently merged with a local device)"
                if device.device in merged_ids
                else ""
            )
            fields[
                vol.Optional(
                    device_option_field("link", device.device),
                    default=current_link,
                    description=(
                        f"{device.name} ({device.sku}) verified local link"
                        f"{merged_note} — choose 'No link' to unlink"
                    ),
                )
            ] = vol.In(link_options)
    return fields


def _merge_cloud_device_options(
    flow: Any, user_input: dict[str, Any]
) -> tuple[dict[str, Any] | None, str | None]:
    """Validate + merge submitted per-device fields (T7/H10).

    Returns ``(options, None)`` or ``(None, error_key)``.  Unshown
    preferences *and* links are preserved; shown preference fields
    set to "default" remove only that device's explicit value.
    One-to-many links, sensor links, SKU mismatches and
    verified-identity mismatches are refused with a form error
    instead of being saved into a silent no-merge / wrong-device
    routing state.
    """
    from .routing import (
        DEVICE_PREFERENCES_OPTION,
        VERIFIED_LINKS_OPTION,
        normalize_identifier,
        parse_device_option_fields,
        parse_device_preferences,
        parse_verified_links,
    )

    options = dict(flow.config_entry.options)
    preferences, links = parse_device_option_fields(user_input)
    shown_prefs = {
        key.removeprefix("device_pref__")
        for key in user_input
        if key.startswith("device_pref__")
    }
    shown_links = {
        key.removeprefix("device_link__")
        for key in user_input
        if key.startswith("device_link__")
    }
    existing_prefs = {
        key: value.value
        for key, value in parse_device_preferences(
            options.get(DEVICE_PREFERENCES_OPTION)
        ).items()
    }
    options[DEVICE_PREFERENCES_OPTION] = {
        **{k: v for k, v in existing_prefs.items() if k not in shown_prefs},
        **preferences,
    }
    existing_links = parse_verified_links(options.get(VERIFIED_LINKS_OPTION))
    merged_links = {
        **{k: v for k, v in existing_links.items() if k not in shown_links},
        **links,
    }
    # One local device -> at most one cloud device.
    seen_locals: dict[str, str] = {}
    for cloud_key, local_unique_id in merged_links.items():
        local_key = normalize_identifier(local_unique_id)
        if local_key in seen_locals and seen_locals[local_key] != cloud_key:
            return None, "link_conflict"
        seen_locals[local_key] = cloud_key
    # Validate newly submitted links against real entries/devices.
    coordinator = getattr(flow.config_entry, "runtime_data", None)
    devices = {
        normalize_identifier(device.device): device
        for device in (getattr(coordinator, "account_devices", None) or [])
    }
    local_by_unique_id = {
        entry.unique_id: entry
        for entry in flow.hass.config_entries.async_entries(DOMAIN)
        if entry.entry_id != flow.config_entry.entry_id and entry.unique_id
    }
    for cloud_key, local_unique_id in links.items():
        entry = local_by_unique_id.get(local_unique_id)
        device = devices.get(cloud_key)
        if entry is None:
            return None, "link_mismatch"
        if device is not None and _link_candidate_problem(entry, device):
            return None, "link_mismatch"
        if _is_passive_sensor_entry(entry):
            return None, "link_mismatch"
    options[VERIFIED_LINKS_OPTION] = merged_links
    return options, None

def _connection_preference_field(current: Any) -> Any:
    """Options/config field for the connection preference.

    Entries created before this option existed have no stored value;
    they default to Automatic (see routing.parse_preference), which
    preserves previous behaviour and all entity/device unique IDs.
    """
    from .routing import parse_preference

    return vol.Optional(
        CONF_CONNECTION_PREFERENCE, default=parse_preference(current).value
    )

_MANUAL_ADDRESS_PATTERN = re.compile(r"^[0-9A-F]{12}$")
_H5055_SERVICE_UUID = "00005550-0000-1000-8000-00805f9b34fb"
# H5610 scan-prefix service UUID 0x1056 (APK BbqConstant.j0).
_H5610_SERVICE_UUID = "00001056-0000-1000-8000-00805f9b34fb"


def _normalize_manual_address(address: str) -> str:
    compact = address.strip().upper().replace(":", "").replace("-", "")
    if not _MANUAL_ADDRESS_PATTERN.fullmatch(compact):
        raise ValueError("invalid BLE address")
    return ":".join(compact[index : index + 2] for index in range(0, 12, 2))


def _advertised_model(name: str | None, service_uuids: Any = ()) -> str | None:
    """Model named by an advertisement, plugs included.

    Plug mapping runs first: it recognises the H5086 chart-data service
    UUID (name may carry no SKU) and reports name/service conflicts and
    unsupported plug SKUs (H5081) instead of guessing.  A conflict or
    unsupported plug returns None here and the caller aborts as
    not_supported rather than falling through to a guessed model.
    """
    if sensor_gap_model_from_ble_name(name) is not None:
        # Leak/gateway/meat/contact/H5210 gaps: no live local path is
        # evidenced (sensor_family_protocol.SOURCE_ONLY_BOUNDARIES).
        # Refuse explicitly; never let a catalogue light profile or a
        # sibling sensor layout claim the advertisement.
        return None
    h5199_model = h5199_model_from_ble_name(name)
    if h5199_model is not None:
        # Dedicated local BLE stack traced in the APK investigation;
        # exact model token only, never a sibling layout.  H5196/H5199
        # are no longer sensor-gap models, so the guard above passes.
        return h5199_model
    plug_match = plug_advertisement_match(name, service_uuids or ())
    if plug_match.status == "matched":
        return plug_match.model
    if plug_match.status in {"conflict", "unsupported"}:
        return None
    uuids = {uuid.lower() for uuid in (service_uuids or ())}
    return (
        model_from_ble_name(name or "")
        or sensor_model_from_ble_name(name or "")
        or ("H5055" if _H5055_SERVICE_UUID in uuids else None)
        or ("H5610" if _H5610_SERVICE_UUID in uuids else None)
    )


class GoveeConfigFlow(ConfigFlow, domain=DOMAIN):
    VERSION = 8

    _discovered: dict[str, Any]
    _pending_device: dict[str, Any]

    @staticmethod
    @callback
    def async_get_options_flow(_config_entry: ConfigEntry) -> GoveeOptionsFlow:
        return GoveeOptionsFlow()

    def _matter_same_device(self, address: str) -> bool:
        """Best-effort: is this MAC already a Matter device in HA?

        Matter node identity is not the BLE MAC in general, so this only
        catches devices whose Matter device-registry entry carries the
        same MAC connection.  A negative result never proves the device
        is absent from Matter; guidance text says so.
        """
        from homeassistant.helpers import device_registry as dr

        wanted = address.strip().lower()
        registry = dr.async_get(self.hass)
        for device in registry.devices.values():
            macs = {
                str(value).strip().lower()
                for kind, value in device.connections
                if kind == dr.CONNECTION_NETWORK_MAC
            }
            if wanted not in macs:
                continue
            for entry_id in device.config_entries:
                entry = self.hass.config_entries.async_get_entry(entry_id)
                if entry is not None and entry.domain == "matter":
                    return True
        return False

    def _fan_counterpart_configured(self, model: str, address: str) -> bool:
        """True when the exact base/advertised counterpart of a known
        fan address is already configured.

        H7101/H7111 advertise on base MAC+1: an entry created from
        the base address (manual/cloud) and a discovery at +1 are
        the same fan, and vice versa.  Only the exact counterpart
        of this address for these two models counts -- a neighbour
        at any other address is never merged.
        """
        if model.strip().upper() not in FAN_ENCRYPTED_MODELS:
            return False
        counterparts = {
            fan_advertised_address(model, address),
            fan_base_address(model, address),
        } - {None, address.strip().upper()}
        if not counterparts:
            return False
        try:
            entries = self.hass.config_entries.async_entries(DOMAIN)
        except Exception:  # noqa: BLE001 - stubbed hass in offline tests
            return False
        return any(
            (entry.unique_id or "").strip().upper() in counterparts
            for entry in entries
        )

    async def async_step_bluetooth(self, discovery_info: BluetoothServiceInfo) -> ConfigFlowResult:
        model = _advertised_model(discovery_info.name, discovery_info.service_uuids)
        if model is None:
            return self.async_abort(reason="not_supported")
        await self.async_set_unique_id(discovery_info.address.strip().upper())
        self._abort_if_unique_id_configured()
        if self._fan_counterpart_configured(model, discovery_info.address):
            return self.async_abort(reason="already_configured")
        decision = matter_routing_decision(
            model,
            matter_same_device=self._matter_same_device(discovery_info.address),
            local_ble_available=True,
        )
        if not decision.create_entry:
            # Already in HA via Matter with no working extra to add here:
            # do not create duplicate basic entities.
            return self.async_abort(reason="matter_duplicate")
        self._discovered = {CONF_MODEL: model}
        if decision.suppress_basic_switch:
            self._discovered[CONF_SUPPRESS_BASIC_SWITCH] = True
        self._matter_guidance = decision.guidance
        # Model only, never the BLE name/MAC (no PII).
        self.context["title_placeholders"] = {"name": model}
        return await self.async_step_bluetooth_confirm()

    async def async_step_bluetooth_confirm(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        model = self._discovered[CONF_MODEL]
        if user_input is None:
            self._set_confirm_only()
            return self.async_show_form(
                step_id="bluetooth_confirm",
                description_placeholders={
                    "model": model,
                    "matter_note": getattr(self, "_matter_guidance", ""),
                    "pairing_note": (
                        "Pairing note: setting this plug up here pairs it "
                        "with Home Assistant. Each pairing issues a new "
                        "key, so the Govee app may lose Bluetooth control "
                        "of this plug (verified on H5083; may apply to "
                        "other plug models). The plug will not be "
                        "re-paired silently."
                        if model in PLUG_MODELS else ""
                    ),
                },
            )
        return await self._async_finish_new_device(self._discovered)

    async def async_step_user(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """Local first; cloud only for devices with no local path."""
        if user_input is None:
            return self.async_show_form(
                step_id="user",
                data_schema=vol.Schema(
                    {
                        vol.Required("transport"): vol.In(
                            {
                                "ble": "Local — Bluetooth (no account)",
                                "lan": "Local — LAN / Wi-Fi (no account)",
                                "matter": "Matter — set up in Home Assistant's Matter integration (basic control; Govee extras via LAN/Bluetooth here)",
                                "cloud": "Cloud — Govee API key (only for devices with no local path)",
                            }
                        )
                    }
                ),
            )
        if user_input["transport"] == "lan":
            return await self.async_step_lan()
        if user_input["transport"] == "matter":
            return await self.async_step_matter()
        if user_input["transport"] == "cloud":
            return await self.async_step_cloud()
        return await self.async_step_manual_ble()

    async def async_step_matter(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """Point Matter-capable models at HA's Matter integration.

        This integration does not implement Matter and creates no entry
        here, so no duplicate basic entities appear.  Govee extras stay
        available by adding the same device over LAN (or Bluetooth for
        plugs with a working extra, e.g. H5086 electric reading); the
        Matter de-duplication check then suppresses the duplicate basic
        switch.  Matter support varies by hardware/firmware revision,
        not just model number, and is not inferred from the SKU.
        """
        if user_input is not None:
            return self.async_abort(reason="matter_setup")
        matter_configured = any(
            entry.domain == "matter"
            for entry in self.hass.config_entries.async_entries()
        )
        self._set_confirm_only()
        return self.async_show_form(
            step_id="matter",
            description_placeholders={
                "matter_state": (
                    "Home Assistant's Matter integration is already set up: "
                    "add the device there (Settings → Devices & services → "
                    "Add integration → Matter, or the device's Matter "
                    "pairing code)."
                    if matter_configured
                    else "Home Assistant's Matter integration is not set up "
                    "yet: add it first (Settings → Devices & services → "
                    "Add integration → Matter), then pair the device with "
                    "its Matter pairing code."
                ),
            },
        )

    async def async_step_cloud(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """Optional Govee Developer API key. No account password, ever."""
        from homeassistant.helpers.aiohttp_client import async_get_clientsession

        from .cloud_api import CloudApiError, CloudAuthError, CloudRateLimitError, async_validate_api_key

        errors: dict[str, str] = {}
        if user_input is not None:
            api_key = str(user_input.get(CONF_API_KEY, "")).strip()
            try:
                devices = await async_validate_api_key(async_get_clientsession(self.hass), api_key)
            except CloudAuthError:
                errors["base"] = "invalid_api_key"
            except CloudRateLimitError:
                errors["base"] = "rate_limited"
            except CloudApiError:
                errors["base"] = "cannot_connect_cloud"
            else:
                await self.async_set_unique_id(CLOUD_UNIQUE_ID)
                self._abort_if_unique_id_configured()
                return self.async_create_entry(
                    title=f"Govee Connect cloud ({len(devices)} device(s) found)",
                    data={CONF_TRANSPORT: TRANSPORT_CLOUD, CONF_API_KEY: api_key},
                    options={
                        # New setup: Automatic includes configured-cloud
                        # backup; no second fallback toggle.
                        CONF_AUTOMATIC_CLOUD_BACKUP: True,
                        CONF_CONNECTION_PREFERENCE: user_input.get(
                            CONF_CONNECTION_PREFERENCE, CONNECTION_PREFERENCE_AUTOMATIC
                        ),
                    },
                )
        return self.async_show_form(
            step_id="cloud",
            data_schema=vol.Schema(
                {
                    vol.Required(CONF_API_KEY): str,
                    _connection_preference_field(None): vol.In(
                        _CONNECTION_PREFERENCE_LABELS
                    ),
                }
            ),
            errors=errors,
        )

    async def async_step_reauth(self, entry_data: dict[str, Any]) -> ConfigFlowResult:
        # Workstream 3 (plug repair): a plug entry reauthenticates by
        # deliberate re-pairing, not by entering a cloud API key.
        entry = getattr(self, "_reauth_entry", None)
        if entry is None:
            entry = self._get_reauth_entry()
        if entry.data.get(CONF_MODEL) in PLUG_MODELS:
            return await self.async_step_reauth_plug_confirm()
        return await self.async_step_reauth_confirm()

    async def async_step_reauth_plug_confirm(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Deliberate plug re-pair after missing/refused credential.

        Confirming discards the stored token and reloads the entry;
        the next poll/control then reads a fresh token (pairing).
        That is a user-initiated re-pair after the warning in the
        form text -- never an automatic retry.  The repair issue is
        cleared by the coordinator on successful authentication.
        """
        entry = getattr(self, "_reauth_entry", None)
        if entry is None:
            entry = self._get_reauth_entry()
        model = entry.data.get(CONF_MODEL, "")
        if user_input is not None:
            data = dict(entry.data)
            data.pop("plug_secret_token", None)
            return self.async_update_reload_and_abort(entry, data=data)
        self._set_confirm_only()
        return self.async_show_form(
            step_id="reauth_plug_confirm",
            description_placeholders={"model": str(model)},
        )

    async def async_step_reauth_confirm(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        from homeassistant.helpers.aiohttp_client import async_get_clientsession

        from .cloud_api import CloudApiError, CloudAuthError, async_validate_api_key

        entry = getattr(self, "_reauth_entry", None)
        if entry is None:
            entry = self._get_reauth_entry()
        errors: dict[str, str] = {}
        if user_input is not None:
            api_key = str(user_input.get(CONF_API_KEY, "")).strip()
            try:
                await async_validate_api_key(async_get_clientsession(self.hass), api_key)
            except CloudAuthError:
                errors["base"] = "invalid_api_key"
            except CloudApiError:
                errors["base"] = "cannot_connect_cloud"
            else:
                return self.async_update_reload_and_abort(
                    entry, data={**entry.data, CONF_API_KEY: api_key}
                )
        return self.async_show_form(
            step_id="reauth_confirm",
            data_schema=vol.Schema({vol.Required(CONF_API_KEY): str}),
            errors=errors,
        )

    async def async_step_manual_ble(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """Run the imported manual Bluetooth setup flow."""
        if user_input is not None:
            try:
                address = _normalize_manual_address(user_input[CONF_ADDRESS])
            except ValueError:
                return self._show_user_form(errors={CONF_ADDRESS: "invalid_address"}, step_id="manual_ble")
            await self.async_set_unique_id(address, raise_on_progress=False)
            self._abort_if_unique_id_configured()
            selected_model = user_input[CONF_MODEL]
            if self._fan_counterpart_configured(selected_model, address):
                return self.async_abort(reason="already_configured")
            passive_sensor = sensor_model_from_ble_name(selected_model) is not None
            service_info = bluetooth.async_last_service_info(self.hass, address, connectable=not passive_sensor)
            if service_info is None and selected_model in FAN_ENCRYPTED_MODELS:
                # Base address entered for a fan that advertises on
                # MAC+1: check the exact advertised counterpart.
                # Its advertised model must still match below, so a
                # neighbouring device is never claimed.
                advertised = fan_advertised_address(selected_model, address)
                if advertised is not None:
                    service_info = bluetooth.async_last_service_info(
                        self.hass, advertised, connectable=True)
            advertised_model = (
                _advertised_model(service_info.name, service_info.service_uuids)
                if service_info is not None
                else None
            )
            if advertised_model is not None and advertised_model != selected_model:
                return self._show_user_form(errors={"base": "model_mismatch"}, step_id="manual_ble")
            decision = matter_routing_decision(
                selected_model,
                matter_same_device=self._matter_same_device(address),
                local_ble_available=True,
            )
            if not decision.create_entry:
                return self._show_user_form(errors={"base": "matter_duplicate"}, step_id="manual_ble")
            if not passive_sensor:
                try:
                    await async_validate_ble_connection(
                        self.hass, address, model=selected_model)
                except BleakError:
                    return self._show_user_form(errors={"base": "cannot_connect"}, step_id="manual_ble")
                except Exception:  # noqa: BLE001 - config flows must surface unexpected validation failures.
                    _LOGGER.exception("Unexpected error validating a Govee BLE device")
                    return self._show_user_form(errors={"base": "unknown"}, step_id="manual_ble")
            self._abort_if_unique_id_configured()
            if selected_model == "H6102":
                return await self.async_step_h6102_firmware()
            data: dict[str, Any] = {CONF_MODEL: selected_model}
            if decision.suppress_basic_switch:
                data[CONF_SUPPRESS_BASIC_SWITCH] = True
            return await self._async_finish_new_device(data)
        return self._show_user_form(step_id="manual_ble")

    async def async_step_lan(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """Delegate local Wi-Fi discovery to the bulk-ported LAN flow."""
        from .lan_config_flow import async_step_lan

        return await async_step_lan(self, user_input)

    async def async_step_reconfigure(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        entry = self._get_reconfigure_entry()
        if entry.data.get(CONF_TRANSPORT) == TRANSPORT_CLOUD:
            # Reuse the reauth form to replace the API key.
            self._reauth_entry = entry  # type: ignore[attr-defined]
            return await self.async_step_reauth_confirm(user_input)
        if CONF_LAN_IP in entry.data:
            # LAN entries have no BLE model to reconfigure; do not show
            # the Bluetooth picker or write a model into LAN data.
            return self.async_abort(reason="not_supported")
        if user_input is not None:
            selected_model = user_input[CONF_MODEL]
            assert entry.unique_id is not None
            passive_sensor = sensor_model_from_ble_name(selected_model) is not None
            service_info = bluetooth.async_last_service_info(
                self.hass, entry.unique_id, connectable=not passive_sensor
            )
            advertised_model = (
                _advertised_model(service_info.name, service_info.service_uuids)
                if service_info is not None
                else None
            )
            if advertised_model is not None and advertised_model != selected_model:
                return self._show_reconfigure_form(entry, errors={"base": "model_mismatch"})
            if selected_model == "H6102":
                return await self.async_step_h6102_firmware()
            return await self._finish_reconfigure(entry, selected_model)
        return self._show_reconfigure_form(entry)

    async def async_step_h6102_firmware(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        if user_input is None:
            return self._show_h6102_firmware_form()
        firmware = user_input.get(CONF_H6102_APP_FIRMWARE)
        # Earlier candidates accepted short forms (3.2.2). Keep stored context
        # visible on reconfigure, but require device-format 3.02.02 before reuse.
        if firmware and FirmwareVersion.parse(firmware) is None:
            return self._show_h6102_firmware_form(errors={CONF_H6102_APP_FIRMWARE: "invalid_firmware"})
        hardware = user_input.get(CONF_H6102_APP_HARDWARE)
        if hardware and FirmwareVersion.parse(hardware) is None:
            return self._show_h6102_firmware_form(errors={CONF_H6102_APP_HARDWARE: "invalid_hardware"})
        pact = user_input.get(CONF_H6102_PACT) or None
        if pact is not None and pact not in H6102_PACTS:
            return self._show_h6102_firmware_form(errors={CONF_H6102_PACT: "invalid_pact"})
        if self.source == SOURCE_RECONFIGURE:
            return await self._finish_reconfigure(
                self._get_reconfigure_entry(), "H6102", firmware or None, pact, hardware or None
            )
        self._abort_if_unique_id_configured()
        data = {CONF_MODEL: "H6102"}
        if firmware:
            data[CONF_H6102_APP_FIRMWARE] = firmware
        if hardware:
            data[CONF_H6102_APP_HARDWARE] = hardware
        if pact:
            data[CONF_H6102_PACT] = pact
        return await self._async_finish_new_device(data)

    async def _async_finish_new_device(self, data: dict[str, Any]) -> ConfigFlowResult:
        model = data[CONF_MODEL]
        self._pending_device = data
        if is_appliance_model(model) or sensor_model_from_ble_name(model) is not None:
            self._abort_if_unique_id_configured()
            return self.async_create_entry(title=f"Govee {model}", data=data)
        if MODEL_PROFILES[model].support_quality is SupportQuality.EXPERIMENTAL:
            self.context["title_placeholders"] = {"name": model}
            return await self.async_step_experimental()
        return await self.async_step_effect_studio()

    async def async_step_experimental(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        model = self._pending_device[CONF_MODEL]
        if user_input is not None:
            self._abort_if_unique_id_configured()
            return await self.async_step_effect_studio()
        issue = MODEL_PROFILES[model].confirmation_issue
        assert issue is not None
        self._set_confirm_only()
        return self.async_show_form(
            step_id="experimental",
            description_placeholders={
                "feedback_url": f"https://github.com/teh-hippo/ha-govee-led-ble/issues/{issue}",
                "qualification": MODEL_PROFILES[model].support_qualification or "",
            },
        )

    async def async_step_effect_studio(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        model = self._pending_device[CONF_MODEL]
        options = {}
        if supported_effect_categories(model):
            if user_input is None:
                self.context.pop("confirm_only", None)
                return self.async_show_form(
                    step_id="effect_studio",
                    data_schema=vol.Schema({vol.Required(CONF_REGISTER_EFFECT_STUDIO, default=True): bool}),
                )
            options[CONF_REGISTER_EFFECT_STUDIO] = user_input[CONF_REGISTER_EFFECT_STUDIO]
        self._abort_if_unique_id_configured()
        return self.async_create_entry(title=f"Govee {model}", data=self._pending_device, options=options)

    async def _finish_reconfigure(
        self,
        entry: ConfigEntry,
        selected_model: str,
        firmware: str | None = None,
        pact: str | None = None,
        hardware: str | None = None,
    ) -> ConfigFlowResult:
        previous_model = entry.data.get(CONF_MODEL)
        data = dict(entry.data)
        data[CONF_MODEL] = selected_model
        data.pop(CONF_H6102_APP_FIRMWARE, None)
        data.pop(CONF_H6102_APP_HARDWARE, None)
        data.pop(CONF_H6102_PACT, None)
        if firmware is not None:
            data[CONF_H6102_APP_FIRMWARE] = firmware
        if hardware is not None:
            data[CONF_H6102_APP_HARDWARE] = hardware
        if pact is not None:
            data[CONF_H6102_PACT] = pact
        excluded = {
            CONF_EFFECT_CATEGORIES,
            CONF_EFFECT_FAMILIES,
            CONF_PREFIX_EFFECT_NAMES,
            CONF_ALWAYS_INCLUDE_CUSTOM_EFFECTS,
        }
        if (
            is_appliance_model(selected_model)
            or selected_model in H5199_MODELS
            or sensor_model_from_ble_name(selected_model) is not None
            or not MODEL_PROFILES[selected_model].state_readable
        ):
            excluded.add(CONF_CONNECTION_MODE)
        options = {key: value for key, value in entry.options.items() if key not in excluded}
        if selected_model != previous_model and (effect_backend := get_effect_backend(self.hass)) is not None:
            await effect_backend.scene_defaults.async_delete_device(entry.entry_id)
            await effect_backend.template_defaults.async_delete_device(entry.entry_id)
            await effect_backend.active_workspaces.async_delete_device(entry.entry_id)
            await effect_backend.device_cache.async_delete_device(entry.entry_id)
        return self.async_update_reload_and_abort(
            entry,
            title=f"Govee {selected_model}",
            data=data,
            options=options,
        )

    def _show_user_form(
        self, *, errors: dict[str, str] | None = None, step_id: str = "user"
    ) -> ConfigFlowResult:
        # Gateway models (H5042/H5043/H5044/H5151) are manual-entry only: their
        # advertised BLE name is unproven, so Bluetooth discovery still
        # refuses them and only an explicit address + model creates a
        # gateway entry (validated by connecting and enumerating).
        models = [*MODEL_PROFILES.keys(), *sorted(APPLIANCE_MODELS), *sorted(PASSIVE_SENSOR_MODELS), *sorted(GATEWAY_MODELS), *sorted(H5199_MODELS)]
        return self.async_show_form(
            step_id=step_id,
            data_schema=vol.Schema(
                {
                    vol.Required(CONF_ADDRESS): str,
                    vol.Required(CONF_MODEL): vol.In(models),
                }
            ),
            errors=errors,
        )

    def _show_reconfigure_form(
        self,
        entry: ConfigEntry,
        *,
        errors: dict[str, str] | None = None,
    ) -> ConfigFlowResult:
        current = entry.data.get(CONF_MODEL)
        models = [*MODEL_PROFILES.keys(), *sorted(APPLIANCE_MODELS), *sorted(PASSIVE_SENSOR_MODELS), *sorted(GATEWAY_MODELS), *sorted(H5199_MODELS)]
        default = current if isinstance(current, str) and current in models else models[0]
        return self.async_show_form(
            step_id="reconfigure",
            data_schema=vol.Schema({vol.Required(CONF_MODEL, default=default): vol.In(models)}),
            errors=errors,
        )

    def _show_h6102_firmware_form(self, *, errors: dict[str, str] | None = None) -> ConfigFlowResult:
        stored = self._get_reconfigure_entry().data if self.source == SOURCE_RECONFIGURE else {}

        def version_field(key: str) -> vol.Optional:
            value = stored.get(key)
            if isinstance(value, str):
                return vol.Optional(key, description={"suggested_value": value})
            return vol.Optional(key)

        return self.async_show_form(
            step_id="h6102_firmware",
            data_schema=vol.Schema(
                {
                    version_field(CONF_H6102_APP_FIRMWARE): str,
                    version_field(CONF_H6102_APP_HARDWARE): str,
                    vol.Optional(CONF_H6102_PACT, default=stored.get(CONF_H6102_PACT, "")): vol.In(
                        {
                            "": "Automatic / unknown",
                            "10/1": "RGBIC Pact 10/1",
                            "10/2": "RGBIC Pact 10/2",
                            "1/1": "Legacy Pact 1/1",
                            "1/2": "Legacy Pact 1/2",
                        }
                    ),
                }
            ),
            errors=errors,
        )


class GoveeOptionsFlow(OptionsFlowWithReload):
    def _lan_options_schema(self) -> vol.Schema:
        """LAN options form (fade + explicit scene-library refresh)."""
        from .lan_govee_helper import CONF_DOWNLOAD_SCENE_LIBRARY

        options = self.config_entry.options
        return vol.Schema(
            {
                _connection_preference_field(
                    options.get(CONF_CONNECTION_PREFERENCE)
                ): vol.In(_CONNECTION_PREFERENCE_LABELS),
                vol.Optional(CONF_FADE, default=options.get(CONF_FADE, DEFAULT_FADE)): vol.All(
                    vol.Coerce(float), vol.Range(min=0)
                ),
                vol.Optional(CONF_FADE_ON, default=options.get(CONF_FADE_ON, DEFAULT_FADE)): vol.All(
                    vol.Coerce(float), vol.Range(min=0)
                ),
                vol.Optional(CONF_FADE_OFF, default=options.get(CONF_FADE_OFF, DEFAULT_FADE)): vol.All(
                    vol.Coerce(float), vol.Range(min=0)
                ),
                # One-shot explicit trigger, always shown unchecked:
                # saving with it checked downloads the scene library
                # once; it is never a standing "keep downloading" flag.
                vol.Optional(CONF_DOWNLOAD_SCENE_LIBRARY, default=False): bool,
            }
        )

    async def async_step_init(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        if self.config_entry.data.get(CONF_TRANSPORT) == TRANSPORT_CLOUD:
            if user_input is not None:
                # Merge so unrelated stored options survive; only the
                # fields shown here are replaced.  Per-device values
                # replace the maps wholesale only when device fields
                # were actually shown/submitted.
                options = dict(self.config_entry.options)
                # Saving this form explicitly confirms the two-mode
                # policy: Automatic includes configured-cloud backup
                # (legacy fallback-off entries are only broadened by
                # this deliberate save, never by the upgrade itself).
                options[CONF_AUTOMATIC_CLOUD_BACKUP] = True
                options.pop(CONF_CLOUD_FALLBACK, None)
                options[CONF_CONNECTION_PREFERENCE] = user_input.get(
                    CONF_CONNECTION_PREFERENCE, CONNECTION_PREFERENCE_AUTOMATIC
                )
                if any(
                    key.startswith(("device_pref__", "device_link__"))
                    for key in user_input
                ):
                    merged, error = _merge_cloud_device_options(
                        self, user_input
                    )
                    if error is not None or merged is None:
                        schema: dict[Any, Any] = {
                            _connection_preference_field(
                                self.config_entry.options.get(
                                    CONF_CONNECTION_PREFERENCE
                                )
                            ): vol.In(_CONNECTION_PREFERENCE_LABELS),
                        }
                        schema.update(_cloud_device_option_fields(self))
                        return self.async_show_form(
                            step_id="init",
                            data_schema=vol.Schema(schema),
                            errors={"base": error or "link_mismatch"},
                        )
                    # Preserve global fields set above; per-device
                    # maps come from the validated merge (unshown
                    # preferences/links preserved, T7).
                    merged[CONF_AUTOMATIC_CLOUD_BACKUP] = options[
                        CONF_AUTOMATIC_CLOUD_BACKUP
                    ]
                    merged.pop(CONF_CLOUD_FALLBACK, None)
                    merged[CONF_CONNECTION_PREFERENCE] = options[
                        CONF_CONNECTION_PREFERENCE
                    ]
                    options = merged
                return self.async_create_entry(data=options)
            schema: dict[Any, Any] = {
                _connection_preference_field(
                    self.config_entry.options.get(CONF_CONNECTION_PREFERENCE)
                ): vol.In(_CONNECTION_PREFERENCE_LABELS),
            }
            schema.update(_cloud_device_option_fields(self))
            return self.async_show_form(
                step_id="init",
                data_schema=vol.Schema(schema),
            )
        # LAN entries use the bulk-ported local API coordinator, which has no
        # BLE profile/effect options but does support its existing fade tuning.
        if CONF_LAN_IP in self.config_entry.data:
            if user_input is not None:
                # Workstream 3 (scene refresh): the catalogue download
                # is explicit and one-shot.  Checking the box and
                # saving downloads it now (internet, once); the stored
                # option is reset to False so reloads/startup never
                # download again.  Unchecked = cache-only, offline.
                from .lan_govee_helper import (
                    CONF_DOWNLOAD_SCENE_LIBRARY,
                    GoveeHelper,
                )

                options = dict(self.config_entry.options)
                options.update(user_input)
                if user_input.get(CONF_DOWNLOAD_SCENE_LIBRARY) and (
                    user_input.get(
                        CONF_CONNECTION_PREFERENCE,
                        options.get(CONF_CONNECTION_PREFERENCE),
                    )
                    == CONNECTION_PREFERENCE_LOCAL_ONLY
                ):
                    # Local only means zero downloads, including an
                    # explicit scene-library refresh.
                    return self.async_show_form(
                        step_id="init",
                        data_schema=self._lan_options_schema(),
                        errors={"base": "scene_download_local_only"},
                    )
                if user_input.get(CONF_DOWNLOAD_SCENE_LIBRARY):
                    sku = self.config_entry.data.get(CONF_LAN_SKU)
                    try:
                        await self.hass.async_add_executor_job(
                            GoveeHelper.refresh_model_scenes,
                            str(sku),
                            self.hass.config.config_dir,
                        )
                    except Exception:  # noqa: BLE001 - surface as form error
                        _LOGGER.exception(
                            "Scene library refresh failed for %s", sku
                        )
                        return self.async_show_form(
                            step_id="init",
                            data_schema=self._lan_options_schema(),
                            errors={"base": "scene_download_failed"},
                        )
                    options[CONF_DOWNLOAD_SCENE_LIBRARY] = False
                return self.async_create_entry(data=options)
            return self.async_show_form(
                step_id="init",
                data_schema=self._lan_options_schema(),
            )
        raw_model = self.config_entry.data.get(CONF_MODEL)
        model = resolve_model(raw_model) if isinstance(raw_model, str) else None
        if model is None:
            # Plugs/appliances/passive sensors have no effect options;
            # that is "no options", not an unsupported model.
            if isinstance(raw_model, str) and is_appliance_model(raw_model):
                if user_input is not None:
                    options = dict(self.config_entry.options)
                    options[CONF_CONNECTION_PREFERENCE] = user_input.get(
                        CONF_CONNECTION_PREFERENCE,
                        CONNECTION_PREFERENCE_AUTOMATIC,
                    )
                    return self.async_create_entry(data=options)
                return self.async_show_form(
                    step_id="init",
                    data_schema=vol.Schema(
                        {
                            _connection_preference_field(
                                self.config_entry.options.get(
                                    CONF_CONNECTION_PREFERENCE
                                )
                            ): vol.In(_CONNECTION_PREFERENCE_LABELS),
                        }
                    ),
                )
            if isinstance(raw_model, str) and (
                sensor_model_from_ble_name(raw_model) is not None
            ):
                return self.async_abort(reason="no_options")
            return self.async_abort(reason="not_supported")
        supported = supported_effect_categories(model)
        readable = MODEL_PROFILES[model].state_readable
        feedback = MODEL_PROFILES[model].confirmation_issue is not None
        if not supported and not readable:
            return self.async_abort(reason="no_options")
        if user_input is not None:
            options = {key: value for key, value in self.config_entry.options.items() if key != CONF_EFFECT_FAMILIES}
            if supported:
                options[CONF_REGISTER_EFFECT_STUDIO] = user_input[CONF_REGISTER_EFFECT_STUDIO]
                options[CONF_EFFECT_CATEGORIES] = [category for category in supported if user_input[category]]
                options[CONF_PREFIX_EFFECT_NAMES] = user_input[CONF_PREFIX_EFFECT_NAMES]
                options[CONF_ALWAYS_INCLUDE_CUSTOM_EFFECTS] = user_input[CONF_ALWAYS_INCLUDE_CUSTOM_EFFECTS]
            if readable:
                options[CONF_CONNECTION_MODE] = user_input[CONF_CONNECTION_MODE]
            if feedback:
                options[CONF_SHOW_EXPERIMENTAL_FEEDBACK] = user_input[CONF_SHOW_EXPERIMENTAL_FEEDBACK]
            if CONF_CONNECTION_PREFERENCE in user_input:
                options[CONF_CONNECTION_PREFERENCE] = user_input[
                    CONF_CONNECTION_PREFERENCE
                ]
            return self.async_create_entry(data=options)
        defaults = default_effect_categories(model)
        current = self.config_entry.options.get(CONF_EFFECT_CATEGORIES, list(defaults))
        prefix_effect_names = self.config_entry.options.get(CONF_PREFIX_EFFECT_NAMES, False)
        always_include_custom_effects = self.config_entry.options.get(CONF_ALWAYS_INCLUDE_CUSTOM_EFFECTS, False)
        connection_mode = self.config_entry.options.get(CONF_CONNECTION_MODE, CONNECTION_MODE_RELEASE)
        schema: dict[Any, Any] = {
            _connection_preference_field(
                self.config_entry.options.get(CONF_CONNECTION_PREFERENCE)
            ): vol.In(_CONNECTION_PREFERENCE_LABELS),
        }
        if readable:
            schema[vol.Required(CONF_CONNECTION_MODE, default=connection_mode)] = vol.In(
                {CONNECTION_MODE_RELEASE: "Release", CONNECTION_MODE_HOLD: "Hold"}
            )
        if supported:
            schema[
                vol.Required(
                    CONF_REGISTER_EFFECT_STUDIO,
                    default=self.config_entry.options.get(CONF_REGISTER_EFFECT_STUDIO, True),
                )
            ] = bool
            schema.update({vol.Required(category, default=category in current): bool for category in supported})
            schema[vol.Required(CONF_PREFIX_EFFECT_NAMES, default=prefix_effect_names)] = bool
            schema[vol.Required(CONF_ALWAYS_INCLUDE_CUSTOM_EFFECTS, default=always_include_custom_effects)] = bool
        if feedback:
            schema[
                vol.Required(
                    CONF_SHOW_EXPERIMENTAL_FEEDBACK,
                    default=self.config_entry.options.get(CONF_SHOW_EXPERIMENTAL_FEEDBACK, True),
                )
            ] = bool
        return self.async_show_form(step_id="init", data_schema=vol.Schema(schema))
