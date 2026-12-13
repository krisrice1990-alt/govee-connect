# Batch packetizer — review F5 (H705A V0Old A1 legacy packetizer)

Date: 2026-12-13. Base: `~/workspace/govee-review/0c7d74a-fix`
(1,250-test baseline). Work tree:
`~/workspace/govee-review/0c7d74a-children/batch-packetizer`.
No push, no install, no live Home Assistant, no hardware claim.

## Finding

`richer_light_upload_protocol.build_h705a_upload` version 1
(V0Old) prepended `0xFE` and set a 120 ms delay but still used
the A3/V1 packetizer with command `0x04`. The APK legacy path
requires A1 framing; FE + delay did not repair that mismatch.

## APK trace (7.6.21 classes10, supplied evidence)

- `DiyControllerNoEventV0Old` builds `MultipleDiyController`
  and calls `MultipleBleBytes.getMultipleWriteBytes`, which
  delegates to `MultipleControllerComm.makeWriteMultipleBytes`.
- `MultipleDiyController.getCommandType()` returns **2**
  (not the modern 4). `AbsMultipleController.getProType()`
  returns `BleProtocolConstants.MULTIPLE_WRITE = -95 = 0xA1`
  for writes; `p()` defaults to 0 and is not overridden.
- `makeWriteMultipleBytes`: `packs = len/16 + (len%16 != 0)`;
  start `generate20Bytes(A1, 02, [0, packs, p()])`; data frames
  `c(A1, 02, pos, 16-byte chunk)` for pos 1..packs (last chunk
  zero-padded to 16); separate end
  `generate20Bytes(A1, 02, [-1])`. Frames are 20 bytes, XOR
  checksum last (`BleUtils.getBCC`).
- Confirmed unchanged: modern H705A `DiyControllerNoEventV0`
  -> `MultipleDiyControllerV1` (command 04) ->
  `getMultipleWriteBytesV1` (A3); H607C
  `DiyControllerNoEventV3` -> `MultiDiyGraffitiControllerV2`
  (command 03) -> `getMultipleWriteBytesV1` (A3).

## Change

- `richer_light_upload_protocol.py`
  - New `multi_legacy_frames(payload)` /
    `reassemble_multi_legacy(frames)`: the APK-derived legacy
    packetizer above. It reuses this repo's existing A1
    command-02 transport framing (`transport.fragment_a1_02` /
    `reassemble_a1_02`), which is byte-identical to the traced
    wire form, instead of duplicating it. Refusals where the
    APK would emit a degenerate/ambiguous sequence and no
    evidenced caller goes: empty payload (APK packs=0) and
    >254 data frames (position 0xFF would collide with the
    end marker). H705A payloads are always non-empty and far
    below the bound.
  - `build_h705a_upload(configured_version=1)` now returns
    command `0x02`, payload `FE + Share0x00 body`, legacy A1
    frames, 120 ms delay. Other versions keep A3 command
    `0x04` exactly. `LEGACY_UPLOAD_COMMANDS = {"H705A": 0x02}`.
  - `is_evidenced_upload_frame` admits legacy `A1 02` shapes
    (start packs>=1 with zero p()/pad, data pos 1..254, end
    `FF` with zero pad) for H705A only; A3 handling unchanged.
  - Module docstring updated: V0/V0Old and H607C packetizers
    are now traced, no longer "not in the packet".
- `generated_protocol_adapter.py`: speculative gate admits
  `A1` frames only via the evidenced-upload check above
  (H705A legacy); other A1/A4 uploads still refused.
- `const.py`: qualification text now states modern A3
  command 0x04 / V0Old legacy A1 command 0x02; coverage
  snapshot regenerated (`docs/coverage-v0.6.8/` CSV + MD,
  4 rows each, counts unchanged: 665 rows, same buckets).

## Tests

New `tests/test_batch_packetizer_f5.py` (8 tests), byte-exact
full-frame fixtures hand-derived from the trace, not only
round-trips:

- Chunk boundaries 16/17/32/33 payload bytes: exact start
  (packs 1/2/2/3), data, and end frames.
- H705A version 1 exact sequence
  `a1020001…a2 / a10201fe00003206ff000000ff00…68 / a102ff…5c`,
  command 0x02, FE payload, 120 ms; direction-pairs effect and
  stored/scene form produce the same legacy frames.
- Modern H705A (versions 0 and 2) stays A3 command 0x04;
  H607C stays A3 command 0x03.
- Gate admits H705A legacy + modern packets, rejects legacy
  frames for H1771/H1AB2/H607C and malformed legacy shapes
  (packs=0, non-zero start pad, non-zero end pad, wrong
  command).
- Refusals: empty payload, >254 packs, non-bytes, declared
  packs mismatch on reassembly.

Full suite: **1,258 tests** (1,250 baseline + 8 new), all
passing, zero skips reported by the runner. (First run showed
the coverage-drift test failing on the qualification-text
change; snapshot regenerated as above, then green.)

## Limits

- Payload construction (`FE + Share0x00 body`) is unchanged
  from the prior evidenced caller; F5 was the packetizer.
- Still experimental / not hardware-verified; session/ack
  behaviour on a real H705A remains unproven.
- No other SKU gained an A1 upload route.
