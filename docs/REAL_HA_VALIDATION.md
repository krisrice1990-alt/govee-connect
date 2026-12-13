# Isolated real Home Assistant validation

The standalone unittest suite uses HA stubs. `tools/real_ha_smoke.py`
provides a separate check against real HA, without importing those stubs.
Run it only with a fresh disposable configuration, no device entries,
no host network, no radio/DBus mounts, and no household config volume.

## Reproduced baseline defect and repair

On HA 2026.12.0, leading-wildcard Bluetooth names in the manifest caused
Bluetooth setup to fail before Govee Connect could load:

```
ValueError: Local name matchers may not have patterns in the first 3
characters because they would match too broadly (*H6005*)
```

Seventeen entries now use indexable SKU prefixes, e.g. `H6005*` and
`H516*`. Existing `Govee_H*`, `ihoment_H*`, `Minger_H*`, `GVH*` and
other prefix/service matchers remain. Arbitrary-prefix substring
matching is not accepted by HA's Bluetooth matcher index. A packaging
regression test rejects wildcards in the first three characters, and
the real-HA script validates names with HA's own matcher implementation.

## Reproduction environment

Validated with `ghcr.io/home-assistant/home-assistant:2026.12.0`, image ID
`sha256:c9919da0a62f34530d1c640e15c4ec145e86360e22c30d6c55fb59304824f6b6`.
The image already supplied requests and govee-local-api; kaitaistruct
0.11 was installed into a separate test dependency directory, not on
any live HA installation. The smoke script uses `skip_pip=True`, so
all manifest dependencies must be supplied before the isolated run.

Example (absolute paths substituted for your checkout/dependency directory):

```sh
docker run --rm --network none --cap-drop ALL \
  --security-opt no-new-privileges --tmpfs /config --tmpfs /tmp \
  -v /absolute/checkout:/work:ro \
  -v /absolute/checkout/custom_components:/config/custom_components:ro \
  -v /absolute/test-dependencies:/deps:ro -e PYTHONPATH=/deps \
  --entrypoint python ghcr.io/home-assistant/home-assistant:2026.12.0 \
  /work/tools/real_ha_smoke.py
```

No ports are published, no host configuration is mounted, and container
state disappears on exit. HA's HTTP listener stays inside the isolated
network namespace. No real Govee account, Bluetooth adapter or device
is used. Import/config/setup failures make the script fail.

## Acceptance boundary

This proves manifest matcher acceptance, real platform imports, base HA
bootstrap, Govee Connect component setup, and the initial configuration
form/schema accepting BLE, LAN, Matter and cloud choices on the stated
HA version. It does not prove device-entry setup, options/unlink,
migration, reload, physical pairing/control, firmware behavior or cloud
credentials. Those remain separate acceptance tasks; do not label the
entire real-HA/hardware checklist complete from this smoke test.

The four branding PNGs are now required tracked assets. Validate an
archive/fresh checkout as well as the development directory; missing
assets must fail packaging rather than skip.

## Lifecycle coverage matrix (0.6.5)

Proven in an isolated real HA 2026.12.0 (synthetic legacy LAN
fixture, recorded 2026-12-13): config-entry migration v7 → v8,
entry loads with the device unreachable, options save to
Cloud only, entity/unique IDs unchanged, reload, unload,
setup and remove. Marker: `ISOLATED_LAN_LIFECYCLE PASS`.
Network-isolation multicast/zeroconf errors appeared in stderr;
that run was not error-free and is not claimed as such.

Not proven in real HA yet (offline fake-harness tests only):
real cloud account entry setup and re-auth; cloud/local
unlink end-to-end; Bluetooth pairing and proxy behaviour;
fingerprint-capture migration; command-path zero-cloud-write
observation under Local only in a live HA (the request-level
zero-traffic assertions in `tests/test_unified_routing.py`
run against a recording fake session, not a live account);
every firmware/model; long-running recovery. Expanding the
real-HA harness to those needs a disposable HA with a fake
cloud endpoint and BLE fixture — documented here rather than
claimed from offline tests.

## Lifecycle matrix expansion (2026-12-13, not yet run in real HA)

`tools/real_ha_lifecycle.py` extends the proven LAN sequence with
assertive rows L1-L4 (legacy migration/options/reload/unload/remove;
fingerprint capture into a manual LAN entry through the production
coordinator bind with a fake device object, wrong-device refusal;
options cancel/invalid value leaving stored options unchanged; a
second current-version LAN entry coexisting) and probe rows P1-P2
(cloud entry with a fake key and BLE entry with no advertisement,
state recorded, no entities asserted for cloud). The authoring
environment had no HA core and no Docker, so **only L1's sequence is
previously proven**; L2-L4/P1-P2 markers must be recorded from a
disposable-container run (command in the script header) before any
of them is claimed. Offline fake-transport coverage of the same
matrix (migration variants, setup-failure cleanup for every branch,
remove branches, link/unlink merge refusal) is in
`tests/test_lifecycle_matrix.py` — that is not real-HA proof.

Still not covered in real HA: cloud/local link-unlink through the
flow manager with a loaded cloud coordinator (needs a fake cloud
endpoint), BLE pairing/proxy behaviour, unload refusal, and
command-path zero-write observation under Local only.
