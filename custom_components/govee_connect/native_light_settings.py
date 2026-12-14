"""Native light settings with exact per-SKU caller evidence (Queue-A).

Wired here: ``LightSwitchH6057Controller`` (APK 7.6.21
controllers trace) -- the only native-setting controller in the
supplied sources whose class names its SKU.  Write is the
``AbsSingleController`` frame ``33 30 <0|1>`` (command type 48),
read is ``AA 30`` and ``parseValidBytes`` reports
``validBytes[0] != 0``.  It is exposed as the ``light_switch``
boolean control with fresh AA readback verification, labelled
experimental/hardware-unproven like every other route here; what
physical sub-light it drives is not stated in the trace, so no
richer name is invented.

Every other traced native-setting serializer (delay-close,
auto-time, energy-saving, light-indicator, without-interrupt,
worry-free-at-night, volume, logo, main-switch, sync-time,
sleep, wake-up, on/off-memory 65/66, prompt-tone, guide-light)
remains unwired: the supplied sources contain the controller
classes but no per-SKU caller/selection evidence, and wiring one
to a guessed SKU would invent coverage.  Each is recorded below
with its single missing artifact.
"""

from __future__ import annotations

from dataclasses import dataclass

from .apk_traced_controllers import frame20

__all__ = [
    "BLOCKED_NATIVE_SETTINGS",
    "BlockedNativeSetting",
    "build_h6057_light_switch",
    "build_h6057_light_switch_query",
    "is_h6057_light_switch_frame",
    "parse_h6057_light_switch_reply",
]

LIGHT_SWITCH_COMMAND = 48  # 0x30, LightSwitchH6057Controller.getCommandType


def build_h6057_light_switch(enabled: bool) -> bytes:
    """``33 30 <0|1>`` zero-padded, XOR checksum (AbsSingleController)."""
    if type(enabled) is not bool:
        raise ValueError("light switch requires a boolean")
    return frame20(0x33, LIGHT_SWITCH_COMMAND, bytes((1 if enabled else 0,)))


def build_h6057_light_switch_query() -> bytes:
    """``AA 30`` read form (constructor ``super(false)``)."""
    return frame20(0xAA, LIGHT_SWITCH_COMMAND)


def is_h6057_light_switch_frame(frame: bytes) -> bool:
    """Exact write/query shapes only; anything else is refused."""
    return frame in (
        build_h6057_light_switch(True),
        build_h6057_light_switch(False),
        build_h6057_light_switch_query(),
    )


def parse_h6057_light_switch_reply(frame: bytes) -> bool | None:
    """``validBytes[0] != 0`` from an ``AA 30`` reply; None if not one."""
    if len(frame) != 20 or frame[0] != 0xAA or frame[1] != LIGHT_SWITCH_COMMAND:
        return None
    checksum = 0
    for byte in frame:
        checksum ^= byte
    if checksum != 0 or frame[2] not in (0, 1):
        return None
    return frame[2] != 0


@dataclass(frozen=True, slots=True)
class BlockedNativeSetting:
    """One traced serializer with no evidenced per-SKU caller."""

    setting: str
    controller: str
    single_artifact: str


_CALLER = (
    "APK caller/selection trace naming the SKU(s) that construct "
    "this controller (settings UI / goods-pact config), or a BLE "
    "capture of the app toggling it on a named SKU"
)

# 82657bd queue re-check (investigation + 91650c5/f175b9e packets
# searched in full): sleep/wake parsers are consumed by named
# families' Info4Detail (H1771, H705A/H706789, H3401,
# straightfloorlamp) -- readback presence only, no write caller;
# on/off-memory has ControllerOnOffMemory callers for H61D3,
# H705A/H706789, H608A, H1771 and straightfloorlamp goods
# 312/377, but that kt controller class itself (command byte /
# plain-vs-typed form selection) is not supplied, and the traced
# OnOffMemoryController defaults cmd 65 with a cmd-66 variant.
# Neither is wired: a parser/caller name without the exact
# write form per SKU would guess coverage.

BLOCKED_NATIVE_SETTINGS: tuple[BlockedNativeSetting, ...] = tuple(
    BlockedNativeSetting(setting, controller, _CALLER)
    for setting, controller in (
        ("delay_close", "DelayCloseController (cmd 11)"),
        ("auto_time", "AutoTimeController (cmd 10)"),
        ("energy_saving", "EnergySavingController (cmd 22, shared with light-indicator)"),
        ("light_indicator", "LightIndicatorController (cmd 22, shared with energy-saving)"),
        ("without_interrupt", "WithoutInterruptController (cmd 53)"),
        ("worry_free_at_night", "WorryFreeAtNightBean (cmd 54, no controller supplied)"),
        ("volume", "VolumeController (cmd 51)"),
        ("logo", "LogoController (cmd 0xA6)"),
        ("main_switch", "MainSwitchController (cmd 1)"),
        ("sync_time", "SyncTimeController (cmd 9, leading fields caller-defined)"),
        ("sleep", "SleepController (cmd 17, enable/startBri/closeTime/curTime; parse consumed by H1771/H705A/H3401/straightfloorlamp Info4Detail, write caller absent)"),
        ("wake_up", "WakeUpController (cmd 18, enable/endBri/hour/min/repeat/wakeTime; parse consumed as sleep, write caller absent)"),
        ("on_off_memory", "OnOffMemoryController (cmd 65, cmd 66 variant; ControllerOnOffMemory callers for H61D3/H705A/H608A/H1771/goods312+377 but that class and its per-SKU form selection are not supplied)"),
        ("prompt_tone", "command 55 + event only; controller class not supplied"),
        ("guide_light", "command 56 + event only; controller class not supplied"),
    )
)
