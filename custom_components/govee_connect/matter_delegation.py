"""Matter delegation decision for Matter-only local models (H601F).

Final batch B (2026-12-13).  Existing tree patterns this extends,
rather than replaces:

* ``plug_protocol.matter_routing_decision`` -- Matter vs local-BLE
  routing/de-duplication for plugs (H5083/H5085/H5089 preferred,
  evidenced BLE layout still available locally).
* ``config_flow.async_step_matter`` -- points the user at HA's
  Matter integration, creates no entry here, so no duplicate
  basic entities appear.
* ``cloud_api.CLOUD_ONLY_ROUTE_NOTES`` -- honest route labelling
  on cloud entities (H601F cloud zones, H5081 cloud-only).

The gap: ``matter_routing_decision`` is plug-shaped -- with its
defaults it would call H601F ``local_ble``, which is false.  H601F
has no LAN API and no BLE control protocol in any evidence
checked (manual Matter Guide; Hubitat Govee Integration V2 "no
LAN API, just Matter"; govee-local-api #182 open, no LAN row);
Matter is its only local route and belongs to HA's Matter
integration, while this integration's evidenced H601F path is
the cloud segmented zones (main 6 / ring 0-5, capability-gated).
This module codes that delegation defensively -- discovery /
labelling / de-duplication guidance only.  It implements no
Matter transport, commissions nothing, and creates no entity;
claiming a Matter endpoint/cluster layout for H601F would need a
commissioning/endpoint dump, which no source here contains.

H5081 is recorded explicitly as NOT a Matter model: it is
AWS/Developer-API only (Wi-Fi-only manual, homebridge wiki LAN
red / AWS green / BLE red), so generic "try Matter" guidance
must never be offered for it.
"""

from __future__ import annotations

from dataclasses import dataclass

__all__ = [
    "MATTER_ONLY_MODELS",
    "NOT_MATTER_MODELS",
    "MatterDelegationDecision",
    "matter_delegation_decision",
    "matter_local_route_note",
]

#: Models whose only evidenced local route is Matter (HA's Matter
#: integration), with provenance.  Absence means no Matter-only
#: claim is made for that SKU -- never inferred by family name.
MATTER_ONLY_MODELS: dict[str, str] = {
    "H601F": (
        "H601F manual Matter Guide; Hubitat Govee Integration V2: "
        "no LAN API, just Matter; govee-local-api #182 open, no "
        "LAN row; absent from HA govee_light_local"
    ),
}

#: Models explicitly evidenced as having no Matter route, so
#: delegation guidance must not be offered for them.
NOT_MATTER_MODELS: dict[str, str] = {
    "H5081": (
        "AWS/Developer-API only: Wi-Fi-only manual (no BLE radio), "
        "homebridge wiki LAN red / AWS green / BLE red; no Matter "
        "evidence anywhere checked"
    ),
}


@dataclass(frozen=True, slots=True)
class MatterDelegationDecision:
    """How a model delegates local control to HA Matter, if it does."""

    model: str
    # matter_setup_plus_cloud | matter_existing_plus_cloud |
    # cloud_only_no_matter | not_matter_only
    route: str
    matter_only_local: bool
    # A local (BLE/LAN/Matter) entry in THIS integration: never
    # for a Matter-only model -- basic local control is HA
    # Matter's, and a duplicate basic entity here would fight it.
    create_local_entry: bool
    guidance: str


def matter_delegation_decision(
    model: str,
    *,
    matter_same_device: bool = False,
) -> MatterDelegationDecision:
    """Delegation/labelling decision; pure, opens no session.

    ``matter_same_device`` is the caller's best-effort registry
    check (see ``config_flow._matter_same_device``); a negative
    never proves absence from Matter, and guidance says so by
    pointing at Matter setup either way.
    """
    model = (model or "").strip().upper()
    if model in NOT_MATTER_MODELS:
        return MatterDelegationDecision(
            model=model,
            route="cloud_only_no_matter",
            matter_only_local=False,
            create_local_entry=False,
            guidance=(
                f"{model} has no Matter route and no local LAN/BLE "
                "route in evidence; it is served here only through "
                "the Govee Developer API when the account reports "
                "its capabilities. Do not try to pair it via Matter."
            ),
        )
    if model not in MATTER_ONLY_MODELS:
        return MatterDelegationDecision(
            model=model,
            route="not_matter_only",
            matter_only_local=False,
            create_local_entry=False,
            guidance=(
                f"No Matter-only verdict is evidenced for {model}; "
                "use its evidenced local/cloud route instead of "
                "inferring Matter support from the model family."
            ),
        )
    if matter_same_device:
        return MatterDelegationDecision(
            model=model,
            route="matter_existing_plus_cloud",
            matter_only_local=True,
            create_local_entry=False,
            guidance=(
                f"{model} is already in Home Assistant via Matter: "
                "basic local control stays with HA's Matter "
                "integration. This integration adds only the "
                "evidenced cloud segmented zones (main / ring) "
                "when the Developer API reports them; no LAN/BLE "
                "route is claimed."
            ),
        )
    return MatterDelegationDecision(
        model=model,
        route="matter_setup_plus_cloud",
        matter_only_local=True,
        create_local_entry=False,
        guidance=(
            f"Local control of {model} is Matter-only: set it up "
            "in Home Assistant's Matter integration with its "
            "Matter pairing code (Settings -> Devices & services "
            "-> Add integration -> Matter). This integration "
            "creates no local entry for it and claims no LAN/BLE "
            "route; its evidenced path here is the cloud "
            "segmented zones (main / ring) when the Developer "
            "API reports them."
        ),
    )


def matter_local_route_note(model: str) -> str | None:
    """Short entity-attribute label, or None if not Matter-only."""
    decision = matter_delegation_decision(model)
    if not decision.matter_only_local:
        return None
    return (
        "local route is Matter (HA Matter integration); "
        "cloud zones here, no LAN/BLE"
    )
