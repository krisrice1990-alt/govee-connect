"""Review-only fixture correction, not a production patch.

Original upstream lifecycle is unchanged and its failure log retained.
Supply the public GoveeDevice.transport field omitted by its synthetic
SimpleNamespace. No status query or sender is suppressed/mocked.

Batch-2 note (2026-12-13): this is the v0.6.8 review's fixture driver
(For Uncle Drive file Govee-v0.6.8-review_lifecycle_transport_fixture.py,
file ID 1e9sVExieNlyP6f8HIymTryiurKu-iPOk, SHA256
fbded1a38dcd808dc47108ba8f606836b0935e732930e93eabdea8112cef0cc6),
copied verbatim except the lifecycle-script path, which resolves
relative to this file instead of the review container's /work mount.
The only change the driver makes to the lifecycle source is adding
exactly ``transport=None`` to the fake_device constructor; production
source, sender and status-query methods are untouched.

Run requires a real Home Assistant 2026.12.0 runtime (see the
lifecycle script header for the container command).  It was NOT run
in this sandbox: no Home Assistant module and no Docker are available
here (see impl-0.6.8/patches/batch2-REPORT.md).  Do not claim a pass.
"""
from pathlib import Path
path = Path(__file__).resolve().parent / "real_ha_lifecycle.py"
source = path.read_text()
# Upstream correction landed (Batch D, v0.7.4 fix work): the
# lifecycle script now carries transport=None itself, so this driver
# is a pass-through.  The needle patch below only fires against a
# pre-correction copy of the script.
if "transport=None" not in source:
    needle = 'fingerprint="AABBCCDDEEFF", sku="H6008", ip="192.0.2.10",'
    assert source.count(needle) == 1
    source = source.replace(needle, needle + ' transport=None,')
    print('REVIEW_ONLY_FIXTURE_CORRECTION: add transport=None to fake_device; production sender unchanged', flush=True)
else:
    print('FIXTURE_ALREADY_CORRECTED_UPSTREAM: running lifecycle as-is', flush=True)
exec(compile(source, str(path), 'exec'), {'__name__': '__main__', '__file__': str(path)})
