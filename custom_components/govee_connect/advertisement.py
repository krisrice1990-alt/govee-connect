"""Non-identifying Govee advertisement Pact/encryption evidence, plus
plug discovery mapping.

Plug mapping itself lives in :mod:`.plug_protocol` (pure, offline
testable); this module re-exports it so discovery code has one
advertisement entry point.  See plug_protocol for the evidence rules:
the shared Govee control service UUID never names a plug model, the
H5086 chart-data service UUID identifies an H5086, and otherwise an
exact bounded SKU token in the advertised name names the model.
"""

from collections.abc import Iterable, Mapping
from dataclasses import dataclass

from .community_ports_protocol import (
    plug_advertisement_state_from_manufacturer_data,
)
from .govee_encryption import GoveeCryptoError, parse_wire
from .plug_protocol import (
    PlugAdvertisementMatch,
    plug_advertisement_match,
    plug_model_from_advertisement,
)

__all__ = [
    "GoveeAdvertisement",
    "PlugAdvertisementMatch",
    "parse_govee_advertisement",
    "plug_advertisement_match",
    "plug_model_from_advertisement",
    "plug_advertisement_state_from_manufacturer_data",
]


@dataclass(frozen=True, slots=True)
class GoveeAdvertisement:
    pact_type: int
    pact_code: int
    supports_encryption: bool


def parse_govee_advertisement(manufacturer_data: Mapping[int, bytes]) -> GoveeAdvertisement | None:
    result = None
    for company_id, payload in manufacturer_data.items():
        if not 0 <= company_id <= 0xFFFF:
            continue
        try:
            parsed = parse_wire("Advertisement", company_id.to_bytes(2, "little") + bytes(payload))
        except GoveeCryptoError:
            continue
        if parsed.magic != b"\x88\xec":
            continue
        result = GoveeAdvertisement(parsed.pact_type, parsed.pact_code, bool(parsed.flags & 0x40))
        if result.supports_encryption:
            return result
    return result


def plug_match_from_service_info(
    name: str | None,
    service_uuids: Iterable[str] = (),
) -> PlugAdvertisementMatch:
    """Plug match for a BluetoothServiceInfo name/service-UUID pair."""
    return plug_advertisement_match(name, service_uuids)

