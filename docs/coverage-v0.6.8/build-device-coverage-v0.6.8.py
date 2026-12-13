"""Regenerate device coverage from the v0.6.8 repo (commit 3c62cae0).

Method (honest label: reconciled regeneration, not a fresh raw-APK re-export):
- APK census: repo docs/APK-SCOPE-INVENTORY.csv (664 rows). Verified identical
  SKU set and per-version asset lists to the v0.6.6 export (0 mismatches).
  Product names are carried verbatim from the v0.6.6 CSV: the inventory CSV
  has no product names, and the raw APK asset trees are not in this sandbox.
  A fresh raw-APK re-export would re-derive names + asset lists from the
  asset JSONs; nothing here re-derives them.
- Registries: extracted fresh from the v0.6.8 tree the same way the repo's
  own tests do (AST-parse const.py; load pure protocol modules by file
  path). No HA startup, account, network or device I/O.
- Light profiles: const.py is comment-only between v0.6.6 (917d2fe) and
  v0.6.8 (3c62cae0) -- verified by git diff -- so the v0.6.6 Details.json
  declared/resolved profiles are carried, AFTER verifying AST membership
  and support_quality match them exactly for all 440 profiles.
- Appliance features/modes: reimplemented from appliance_coordinator.py
  logic over the fresh family table; verified to reproduce the carried
  appliance_features for every appliance SKU.
- LAN dependency: govee-local-api is not installed in this sandbox, so
  lan_dependency_features (int/None per SKU) is carried from the v0.6.6
  Details.json. The dependency is unchanged (manifest >=3.1.0; 3.3.1 is
  what HA 2026.12 installs per lan_controller_compat.py). LAN text is
  recomputed from the carried feature bits.
- SOURCE_ONLY_BOUNDARIES: loaded fresh from sensor_family_protocol.py --
  this picks up the H5901 water_timer boundary added in v0.6.7/0.6.8.

Stale v0.6.6 cells corrected here: V066-R1 (268 LAN rows), V066-R2
(H7161/H7162), V066-R3 (H5058), H6022's R1 line, H5089's "stale support
docs" line. All five are FIXED in code at v0.6.8; the remaining-work text
now records the fix and what proof is still outstanding instead.
"""
import ast, csv, dataclasses, importlib.util, json, pathlib, sys
from collections import Counter

REPO = pathlib.Path('/home/hatch/workspace/govee-review/coverage-0.6.8/work/repo')
V066_DIR = pathlib.Path('/home/hatch/workspace/govee-review/uncle-2026-12-13')
OUT = pathlib.Path('/home/hatch/workspace/govee-review/coverage-0.6.8')
BASE_COMMIT = '3c62cae0e399af7f45f53b7935a1003e6dbaa097'
BASE_SHORT = '3c62cae0'
PKG = REPO / 'custom_components' / 'govee_connect'

# ---------------------------------------------------------------- inputs
old_rows = {r['sku']: r for r in csv.DictReader((V066_DIR / 'Govee-v0.6.6-Device-Coverage.csv').open())}
old_details = json.loads((V066_DIR / 'Govee-v0.6.6-Device-Coverage-Details.json').read_text()) \
    if (V066_DIR / 'Govee-v0.6.6-Device-Coverage-Details.json').exists() \
    else json.loads(pathlib.Path('/home/hatch/workspace/govee-review/coverage-0.6.8/inputs/Govee-v0.6.6-Device-Coverage-Details.json').read_text())
inv_rows = list(csv.DictReader((REPO / 'docs' / 'APK-SCOPE-INVENTORY.csv').open()))
members = {}
for r in inv_rows:
    for ver in ('7.6.21', '7.7.10'):
        files = [f.strip() for f in r[ver + '_assets'].replace(';', ',').split(',') if f.strip()]
        if files:
            members.setdefault(r['sku'], {})[ver] = set(files)
names = {sku: old_rows[sku]['product_name'] for sku in members}
assert set(members) == set(old_rows), 'inventory SKU set != v0.6.6 CSV SKU set'
assert len(members) == 664 and len(names) == 664

# ------------------------------------------------------- const.py via AST
def _strings(node, env):
    if isinstance(node, ast.Constant) and isinstance(node.value, str):
        return [node.value]
    if isinstance(node, (ast.Set, ast.Tuple, ast.List)):
        return [s for elt in node.elts for s in _strings(elt, env)]
    if isinstance(node, ast.BinOp):
        return _strings(node.left, env) + _strings(node.right, env)
    if isinstance(node, ast.Name):
        return _strings(env[node.id], env) if node.id in env else []
    if isinstance(node, ast.Call) and getattr(node.func, 'id', '') == 'frozenset' and node.args:
        return _strings(node.args[0], env)
    return []

def _const_catalogues():
    tree = ast.parse((PKG / 'const.py').read_text())
    env = {}
    portable = None
    for node in tree.body:
        if isinstance(node, (ast.Assign, ast.AnnAssign)):
            target = node.targets[0] if isinstance(node, ast.Assign) else node.target
            if isinstance(target, ast.Name):
                if target.id == '_LEGACY_GENERIC_RGB_MODELS' and portable is None:
                    portable = _strings(node.value, env)
                env[target.id] = node.value
        elif isinstance(node, ast.AugAssign) and isinstance(node.target, ast.Name):
            env[node.target.id] = ast.BinOp(left=env[node.target.id], op=ast.Add(), right=node.value)
    def quality(node, seen=()):
        if isinstance(node, ast.Name):
            return quality(env[node.id], seen + (node.id,)) if node.id not in seen else 'EXPERIMENTAL'
        if isinstance(node, ast.Call):
            for kw in node.keywords:
                if kw.arg == 'support_quality' and isinstance(kw.value, ast.Attribute):
                    return kw.value.attr
            if getattr(node.func, 'id', '') == 'replace' and node.args:
                return quality(node.args[0], seen)
        return 'EXPERIMENTAL'
    profiles = {}
    mp = env['MODEL_PROFILES']
    for key, value in zip(mp.keys, mp.values):
        if isinstance(key, ast.Constant):
            profiles[key.value] = quality(value)
    for node in tree.body:
        if (isinstance(node, ast.Assign) and isinstance(node.targets[0], ast.Subscript)
                and getattr(node.targets[0].value, 'id', '') == 'MODEL_PROFILES'
                and isinstance(node.targets[0].slice, ast.Constant)):
            profiles[node.targets[0].slice.value] = quality(node.value)
        if isinstance(node, ast.For) and isinstance(node.iter, ast.Tuple):
            pairs = [ast.literal_eval(elt) for elt in node.iter.elts if isinstance(elt, ast.Tuple)]
            for sku, _ct in pairs:
                profiles[sku] = 'EXPERIMENTAL'
    sets = {name: _strings(env[name], env) for name in (
        'ICE_MAKER_MODELS', 'SIMPLE_POWER_APPLIANCE_MODELS', 'PLUG_MODELS',
        'KETTLE_TEMPERATURE_MODELS',
        '_LEGACY_GENERIC_RGB_MODELS', '_HOMEBRIDGE_DEFAULT_BLE_RGB_MODELS')}
    sets['_PORTABLE_GENERIC_RGB_MODELS'] = portable
    return sets, profiles, sorted(set(sets['_LEGACY_GENERIC_RGB_MODELS']))

SETS, AST_PROFILES, CATALOGUE = _const_catalogues()
APPLIANCE_MODELS = set(SETS['ICE_MAKER_MODELS']) | set(SETS['SIMPLE_POWER_APPLIANCE_MODELS']) | set(SETS['PLUG_MODELS'])
PLUG_MODELS = set(SETS['PLUG_MODELS'])

# ModelProfile dataclass field order (from const.py) -- the original
# builder listed revision-dependent fields in this order. The local
# Details.json copy was re-serialized with sorted keys by the Drive
# download, so dict order there cannot reproduce it; use the AST order.
_field_tree = ast.parse((PKG / 'const.py').read_text())
FIELD_ORDER = []
for _node in _field_tree.body:
    if isinstance(_node, ast.ClassDef) and _node.name == 'ModelProfile':
        FIELD_ORDER = [t.target.id for t in _node.body
                       if isinstance(t, ast.AnnAssign) and isinstance(t.target, ast.Name)]
assert len(FIELD_ORDER) == 114, len(FIELD_ORDER)
# MODEL_PROFILES literal holds only the 44 explicit profiles; the 396
# catalogue-derived rows are added by MODEL_PROFILES.update() over the
# catalogue lists, so they are verified against CATALOGUE instead.
carried_declared = {s: v['declared_light_profile'] for s, v in old_details.items() if v['declared_light_profile'] is not None}
assert set(AST_PROFILES) == {s for s, p in carried_declared.items() if p['support_quality'] != 'catalogue-derived'}, 'AST explicit keys != carried explicit keys'
assert set(CATALOGUE) == {s for s, p in carried_declared.items() if p['support_quality'] == 'catalogue-derived'}, 'AST catalogue != carried catalogue keys'
for sku, q in AST_PROFILES.items():
    norm = q.lower().replace('_', '-')
    assert norm == carried_declared[sku]['support_quality'], (sku, norm, carried_declared[sku]['support_quality'])
assert len(CATALOGUE) == 396 and len(AST_PROFILES) == 44 and len(carried_declared) == 440
assert len(APPLIANCE_MODELS) == 65  # 57 appliances + 8 plugs; H713D has no census row -> 64 wired rows

# ------------------------------------------------- pure modules by path
def _load(name):
    spec = importlib.util.spec_from_file_location(f'cov068_{name}', PKG / f'{name}.py')
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module

SENSOR = _load('sensor_protocol')
SENSOR_FAMILY = _load('sensor_family_protocol')
APPLIANCE_FAMILY = _load('appliance_family_protocol')
PLUG = _load('plug_protocol')

# --------------------------------- appliance features/modes, reimplemented
# from appliance_coordinator.py logic over the fresh family table.
_coord_tree = ast.parse((PKG / 'appliance_coordinator.py').read_text())
_coord_consts = {}
for _node in _coord_tree.body:
    if isinstance(_node, ast.Assign) and isinstance(_node.targets[0], ast.Name):
        _name = _node.targets[0].id
        if _name in ('_KETTLE_MODE_TEMP_MODELS', '_AUTO_REFUSED_FAMILIES', '_GEAR_ONLY_FAMILIES',
                     '_AUTO_HUMIDITY_MODELS', '_CHILD_LOCK_FAMILIES', '_AIR_STATE_FAMILIES', '_TIMER_FAMILIES'):
            _val = _node.value
            if isinstance(_val, ast.Call) and getattr(_val.func, 'id', '') == 'frozenset':
                _val = _val.args[0]
            _coord_consts[_name] = set(ast.literal_eval(_val))
KETTLE_TEMP = _coord_consts['_KETTLE_MODE_TEMP_MODELS']
AUTO_REFUSED = _coord_consts['_AUTO_REFUSED_FAMILIES']
GEAR_ONLY = _coord_consts['_GEAR_ONLY_FAMILIES']
AUTO_HUM = _coord_consts['_AUTO_HUMIDITY_MODELS']
CHILD_LOCK = _coord_consts['_CHILD_LOCK_FAMILIES']
AIR_STATE = _coord_consts['_AIR_STATE_FAMILIES']
TIMER_FAMS = _coord_consts['_TIMER_FAMILIES']
LocalVerdict = APPLIANCE_FAMILY.LocalVerdict

def controllable_modes(model):
    fam = APPLIANCE_FAMILY.family_for_model(model)
    if fam is None or fam.mode_write_pro is None:
        return ()
    if fam.family in ('humidifier_h7149', 'purifier_h7126'):
        return ()
    if fam.family.startswith('kettle_'):
        if model.strip().upper() not in KETTLE_TEMP:
            return ()
        return tuple(fam.modes)
    modes = []
    for mode in fam.modes:
        if mode == 'custom':
            continue
        if mode == 'auto' and fam.family in AUTO_REFUSED:
            continue
        modes.append(mode)
    if modes == ['gear']:
        return ()
    return tuple(modes)

def appliance_features(model):
    model = model.strip().upper()
    fam = APPLIANCE_FAMILY.family_for_model(model)
    if fam is None or model in PLUG_MODELS:
        return frozenset()
    if fam.verdict is LocalVerdict.INSUFFICIENT and fam.family != 'humidifier_h7149':
        return frozenset()
    features = set()
    if 'gear' in fam.modes or fam.family in GEAR_ONLY:
        features.add('gear')
    if controllable_modes(model):
        features.add('mode')
    if model in AUTO_HUM:
        features.add('auto_humidity')
    if fam.family in ('heater_h7130', 'heater_h7132', 'heater_h7135'):
        features.add('constant_temp')
    if fam.family == 'heater_h7133':
        features.add('constant_temp_read')
    if fam.family in CHILD_LOCK:
        features.add('child_lock')
    if fam.family in ('fan_h7111', 'fan_h7105'):
        features.add('shake')
    if fam.family in AIR_STATE or fam.family == 'purifier_h7122':
        features.add('air_quality')
    if 'filter_state' in fam.capabilities:
        features.add('filter')
    if fam.family in TIMER_FAMS:
        features.add('timer')
    if fam.family in ('kettle_h7170', 'kettle_h7171', 'kettle_h7173', 'ice_maker_h7172'):
        features.add('delay_start')
    if fam.family in ('kettle_h7170', 'kettle_h7171', 'kettle_h7173'):
        features.add('keep_warm')
    if model in KETTLE_TEMP:
        features.add('kettle_mode_temp')
    if fam.family == 'ice_maker_h7172':
        features.add('ice_size')
    if 'equipment_status' in fam.capabilities:
        features.add('equipment_status')
    if fam.family == 'diffuser_h7161':
        features.add('h7161_custom')
    if fam.family == 'heater_h7133':
        features.add('swing_leaf')
    if fam.family == 'heater_h7130':
        features.add('rotate')
        features.add('not_disturb')
    if fam.family == 'humidifier_h7145':
        features.add('water_level')
    if fam.family == 'dehumidifier_h7151':
        features.add('dehumidifier_state')
    if fam.family == 'humidifier_h7140':
        features.add('gear_position')
    if model == 'H7170':
        features.add('kettle_diy')
    return frozenset(features)

# Verify reimplementation reproduces the carried appliance_features.
for sku in sorted(APPLIANCE_MODELS):
    if sku not in old_details:
        continue  # H713D has no census row
    assert sorted(appliance_features(sku)) == sorted(old_details[sku]['appliance_features']), sku
# Verify fresh family table matches carried appliance_family.
for sku, v in old_details.items():
    fam = APPLIANCE_FAMILY.family_for_model(sku)
    carried = v['appliance_family']
    if carried is None:
        assert fam is None, sku
    else:
        assert fam is not None and fam.family == carried['family'], sku

# ------------------------------------------------------------------ lists
PARITY = set('H1771 H1A43 H1AB2 H6020 H605C H607C H6093 H60B2 H6117 H6127 H612A H6138 H6139 H6159 H617E H617F H6182 H618A H619A H61E5 H7029 H705A H70C2 H8604'.split())
R1_FIXED = ('V066-R1 FIXED in v0.6.8: LAN binding/raw-send via lan_controller_compat.py '
            '(public protocols readiness with private fallbacks; no direct ._transports '
            'dereference in lan_coordinator.py). Fresh unmodified real-HA lifecycle re-run '
            'still outstanding as execution proof.')
R2_FIXED = ('V066-R2 FIXED in v0.6.8: explicit voice volume/code zero preserved by '
            'appliance_coordinator.py (None filled from known state, else raises rather '
            'than inventing a value).')
EXTRA = {
 'H60B0': ('onboard music presets; top/side/bottom power; bottom-zone Kelvin; ripple speed',
           'Preset/zone state optimistic; music readback and remaining device-resident custom/palette features unresolved; do not recreate phone audio processing'),
 'H6022': ('LAN-only matrix scene services and music presets',
           'V066-R1 LAN compat fixed in v0.6.8; matrix/music physical acceptance not verified here'),
 'H601F': ('conditional CLOUD segmented zones: main 6, ring 0-5; optimistic',
           'Local zone serializer/caller/transport not implemented; cloud zones do not resolve local gap'),
 'H1250': ('', 'Local zone/caller route unresolved; dead cloud main/background toggles suppressed; do not guess account/AWS frames'),
 'H1880': ('', 'APK-listed projector; no exact dedicated local whole-device serializer/caller established; generic row is not proven projector support'),
 'H6138': ('pure scene/music/read helpers in apk_trace_protocol (NOT live rich-profile wiring)',
           'Rich profile/status/effect integration and runtime routing still missing; pure helpers are not completion'),
 'H5081': ('', 'No proven implemented local plug transport/protocol; APK listing does not establish BLE'),
 'H5901': ('pure valve/read/gateway-status/IoT grammar, NOT live control',
           'Live local session/entities absent; prove close/duration/failure safety before wiring valve writes'),
 'H5054': ('', 'RF leaf; no direct BLE path established; gateway-local/RF acquisition absent, do not promise Developer API leak events'),
 'H5058': ('pure gateway leak parsers/volume builder, NOT live acquisition',
           'Gateway session/acquisition/entities missing; V066-R3 FIXED in v0.6.8 (offline battery parser keeps valid[10] & 0x7F) -- battery is no longer the blocker'),
 'H5059': ('pure gateway leak parser, NOT live acquisition', 'Live gateway session/acquisition/entities missing'),
 'H5830': ('pure gateway leak parser, NOT live acquisition', 'Live gateway session/acquisition/entities missing'),
 'H5127': ('occupancy/motion advertisements; pure settings/status grammar separate',
           'Settings/extras acquisition and entity wiring incomplete; do not count pure setters as live controls'),
 'H5129': ('legacy temperature/humidity/battery entities only UNVERIFIED diagnostic; pure motion-settings grammar',
           'APK says Outdoor Motion Sensor: motion acquisition unresolved; climate interpretation not proven; no valid motion coverage claim'),
 'H5107': ('live dual-slot sub-sensor advertisements; additional gateway status/warning ingest parsers',
           'Gateway status/warning acquisition missing; advertise live subset separately'),
 'H5109': ('pool parsers and ingest entities only; NO proven live acquisition',
           'Live gateway/scan-record acquisition route missing'),
 'H5310': ('pool parsers and ingest entities only; pure warning-close builder',
           'Live gateway/scan-record acquisition route missing'),
 'H5089': ('two outlets, total switch, night-light on/value, child lock; pure wake/sleep helpers',
           'RGB and wake/sleep live entity wiring incomplete; verify ack/readback/rejections; support docs reconciled in v0.6.7/0.6.8 (night-light/total/child-lock traced)'),
 'H5086': ('energy/current/voltage/power; child lock; electric notification parsing',
           'Energy/runtime units and real-load readings unverified; source-only indicator/power-warning functions need explicit wiring check'),
 'H7106': ('', 'Beyond-power appliance layout insufficient; do not infer sibling controls'),
 'H7112': ('', 'Beyond-power appliance layout insufficient; mode bean is not a write serializer'),
 'H7149': ('rhythm write per family path', 'Beyond evidenced power/rhythm functions unresolved'),
 'H5210': ('', '7.7.10 resource-listed; no exact local advertisement/GATT parser established'),
}
for sku in ('H5040', 'H5041', 'H5042', 'H5043', 'H5044', 'R5044', 'H5151'):
    EXTRA[sku] = ('some pure gateway enumeration/read/parse helpers; not a live gateway entry',
                'Gateway discovery/identity, session/auth, reassembly, sub-device acquisition and safe steady-state behavior missing; use existing APK helpers first')
for sku in ('H5192', 'H5194', 'H5196', 'H5199', 'H5610'):
    EXTRA[sku] = ('', 'No proven live local meat-probe parser/acquisition; inspect exact APK callers; cloud account-MQTT evidence is not direct BLE')
for sku in ('H5023', 'H5024', 'H5026'):
    EXTRA[sku] = ('', 'No proven live local contact/motion acquisition; gateway/RF requirements unresolved; no generic light fallback')

def clean(value):
    if dataclasses.is_dataclass(value):
        return {f.name: clean(getattr(value, f.name)) for f in dataclasses.fields(value)}
    if isinstance(value, dict):
        return {str(k): clean(v) for k, v in value.items()}
    if isinstance(value, (tuple, list, set, frozenset)):
        return [clean(v) for v in sorted(value, key=str)] if isinstance(value, (set, frozenset)) else [clean(v) for v in value]
    if callable(value):
        return value.__module__ + '.' + value.__name__
    if isinstance(value, bytes):
        return value.hex()
    if isinstance(value, (str, int, float, bool)) or value is None:
        return value
    return str(value)

def _g(d, k, default=None):
    return d.get(k, default) if isinstance(d, dict) else default

# ------------------------------------------------------------------- rows
rows = []
details = {}
for sku in sorted(members):
    old = old_details[sku]
    declared_profile = old['declared_light_profile']
    profile = declared_profile
    resolved_profile = old['unknown_identity_light_profile']
    revision_note = 'No additional revision gate identified in profile metadata'
    if resolved_profile is not None:
        profile = resolved_profile
        # Dataclass field order, as the original builder produced it.
        changed = [k for k in FIELD_ORDER if declared_profile.get(k) != resolved_profile.get(k)]
        changed += [k for k in declared_profile if k not in FIELD_ORDER and declared_profile.get(k) != resolved_profile.get(k)]
        revision_note = ('Identity unknown: conservative device_profile used; revision-dependent fields='
                         + ', '.join(changed) + '; eligible variants require actual firmware/hardware/Pact/string identity')
    family = APPLIANCE_FAMILY.family_for_model(sku)
    boundaries = [v for (model, key), v in SENSOR_FAMILY.SOURCE_ONLY_BOUNDARIES.items() if model == sku]
    ble, missing, source, kind = [], [], [], []
    if profile:
        quality = _g(profile, 'support_quality')
        kind.append('catalogue-basic light' if quality == 'catalogue-derived' else 'explicit light profile (' + str(quality) + ')')
        operations = sorted(_g(profile, 'command_operations') or [])
        ble.append('profile-declared light commands: ' + (', '.join(operations) if operations else 'grammar-default operations (see exact profile flags in JSON)'))
        if _g(profile, 'supports_rgb'):
            ble.append('RGB')
        if _g(profile, 'supports_color_temperature'):
            ble.append('Kelvin ' + str(_g(profile, 'min_color_temp_kelvin')) + '-' + str(_g(profile, 'max_color_temp_kelvin')))
        if _g(profile, 'supports_segment_writes'):
            ble.append('segment RGB (' + str(_g(profile, 'segment_count')) + ')')
        if _g(profile, 'supports_segment_brightness'):
            ble.append('segment brightness')
        if _g(profile, 'supports_segment_color_temperature'):
            ble.append('segment Kelvin')
        if _g(profile, 'supports_scenes'):
            ble.append('scenes (profile qualified)')
        if _g(profile, 'music_modes'):
            ble.append('music presets: ' + ', '.join(_g(profile, 'music_modes')))
        if _g(profile, 'supports_video_mode'):
            ble.append('device video modes: ' + ', '.join(_g(profile, 'video_modes') or []))
        if _g(profile, 'boolean_controls'):
            ble.append('settings: ' + ', '.join(sorted(_g(profile, 'boolean_controls'))))
        if _g(profile, 'supports_power_on_behaviour'):
            ble.append('power-on behavior')
        if _g(profile, 'dreamview_operations'):
            ble.append('device DreamView: ' + ', '.join(sorted(_g(profile, 'dreamview_operations'))))
        source.append('const.MODEL_PROFILES[' + sku + ']')
        if quality == 'catalogue-derived':
            missing.append('Exact-SKU legacy RGB/brightness grammar acceptance unproven; no model-specific CT/scene/music/segment/readback claim; trace applicable APK features before richer port')
        elif not _g(profile, 'status_grammar') and not _g(profile, 'read_domains'):
            missing.append('No profile status/read-domain declaration; do not call sent state observed')
        missing.append('Complete APK feature parity not certified; non-advertised flags are not proof of absent hardware features')
    if sku in APPLIANCE_MODELS:
        kind.append('plug' if sku in PLUG_MODELS else 'appliance')
        if sku in PLUG_MODELS:
            cap = PLUG.capability_for(sku)
            ble.append('authenticated outlet switching: ' + str(cap.outlets) + ' outlet(s); extras=' + ', '.join(PLUG.plug_entity_keys(sku)))
            source.append('plug_protocol.capability_for / plug_entity_keys')
        else:
            ble.append('primary power')
            features = sorted(appliance_features(sku))
            if features:
                ble.append('wired appliance feature selector: ' + ', '.join(features))
            modes = controllable_modes(sku)
            if modes:
                ble.append('mode choices: ' + ', '.join(modes))
            if sku in SETS['ICE_MAKER_MODELS']:
                ble.append('ice-maker work status')
            if sku in SETS['KETTLE_TEMPERATURE_MODELS']:
                ble.append('water temperature')
            if family and family.gates:
                missing.append('family gate: ' + family.gates)
            source.append('appliance_features / controllable_modes / appliance_protocol')
            missing.append('Preserve identity/revision gates; any remaining APK device functions require exact caller evidence, not family-name inheritance')
        if family:
            source.extend(family.evidence)
    if sku in SENSOR.PASSIVE_SENSOR_MODELS:
        kind.append('passive sensor')
        if sku in SENSOR.PASSIVE_CLIMATE_SENSOR_MODELS:
            ble.append('advertisement temperature/humidity/battery' + (' (UNVERIFIED for this SKU)' if sku == 'H5129' else ''))
        if sku in SENSOR.PASSIVE_PROBE_SENSOR_MODELS:
            ble.append(str(SENSOR.probe_count(sku)) + ' probe temperatures/high alarms (fields depend on received packets)')
            if sku == 'H5198':
                ble.append('probe low alarms')
            if sku == 'H5191':
                ble.append('ambient temperature')
        if sku in SENSOR.PASSIVE_ENVIRONMENT_SENSOR_MODELS:
            ble.append('temperature/humidity; ' + ('CO2' if sku == 'H5140' else 'PM2.5'))
        if sku in SENSOR.PASSIVE_DUAL_PROBE_SENSOR_MODELS:
            ble.append('two probes/humidity/battery, rotating readings')
        if sku in SENSOR.PASSIVE_SIX_PROBE_SENSOR_MODELS:
            ble.append('six probe temperatures/battery, rotating pairs')
        if sku in SENSOR.PASSIVE_MULTI_SENSOR_MODELS:
            ble.append('role-keyed local/remote climate readings')
        if sku in SENSOR.PASSIVE_ENCRYPTED_EVENT_SENSOR_MODELS:
            event = {'H5121': 'motion event', 'H5123': 'window binary state', 'H5124': 'vibration event', 'H5130': 'pressure binary state and press event'}.get(sku, 'button press event')
            ble.append('encrypted advertisement ' + event + '; battery')
            missing.append('Encrypted event decoding requires appropriate key/commissioning data; not proof credentials can be acquired for every unit')
        if sku in SENSOR.ACTIVE_SCAN_MODELS:
            ble.append('active scan required')
        source.append('sensor_protocol registries; sensor.py/binary_sensor.py/event.py')
        if sku not in ('H5129', 'H5109', 'H5310'):
            missing.append('Read-only sensor path; no claim of device settings absent explicit settings wiring')
    if sku in EXTRA:
        done, todo = EXTRA[sku]
        if done:
            ble.append(done)
        missing.append(todo)
    if sku in PARITY:
        missing.append('Named teh-hippo richer-profile parity gap: port applicable command/status/effect dependencies and catalogue; basic or existing explicit profile is not full parity')
    if sku in ('H7161', 'H7162'):
        missing.append(R2_FIXED)
    if sku == 'H5089':
        missing.append('Night-light value coordinator setter exists but no dedicated value number entity found in number.py; do not imply value has a ready-made HA slider')
    if resolved_profile is not None:
        missing.append(revision_note)
    if sku in ('H7101', 'H7111'):
        missing.append('Encrypted fan identity/session and oscillation route conflicts still need physical validation')
    if sku in ('H1232', 'H1252'):
        missing.append('Experimental masked ceiling writes optimistic; no evidenced segment readback; H1252-only CT/zone switches must not be assigned to H1232')
    if sku in ('H5160', 'H5161'):
        missing.append('Pairing/authentication, three outlets, readback, reconnect/proxy/app coexistence need real-device verification')
    if not kind:
        kind.append('no dedicated BLE runtime registry')
        if not ble:
            ble.append('No dedicated BLE light/appliance/passive-sensor path found in runtime registries')
        missing.append('Establish applicable APK transport/caller and implement discovery/auth/acquisition/entities, or document evidenced route limitation; asset listing alone is not protocol proof')
    cap_features = old['lan_dependency_features']
    lantext = 'No explicit SKU row in inspected LAN dependency; not proof device lacks LAN'
    if cap_features is not None:
        flags = int(cap_features)
        available = ['power/status (controller)']
        for bit, label in [(1, 'RGB'), (2, 'Kelvin'), (4, 'brightness'), (8, 'segments'), (16, 'scenes')]:
            if flags & bit:
                available.append(label)
        # segment count is not in the carried JSON; the v0.6.6 text carried it.
        # Recover it from the old row text (verified unchanged dependency).
        import re as _re
        _m = _re.search(r'segment count=(\d+)', old['row']['lan_declared'])
        seg = _m.group(1) if _m else '0'
        lantext = 'Declared by dependency: ' + ', '.join(available) + '; segment count=' + seg + '; CONDITIONAL on firmware LAN API'
        missing.append(R1_FIXED)
        source.append('govee-local-api 3.3.1 GOVEE_LIGHT_CAPABILITIES[' + sku + ']')
    else:
        missing.append('No explicit dependency LAN SKU entry; investigate only if APK local transport evidence applies')
    cloud = 'Unknown per SKU without Developer API capability response; generic cloud code is conditional, NOT verified device coverage'
    if sku == 'H601F':
        cloud = 'Conditional segmented main/ring zones + reported normal light capabilities; no local zone equivalence'
    if sku in ('H5054', 'H5058', 'H5059', 'H5830'):
        cloud = 'Developer API leak alerts not delivered/promised; account cloud protocols are distinct and not implemented here'
    hardware = 'Historical owner-verified RGB + approximately 5000 K only; not every feature/transport/current release' if sku == 'H613E' else 'Not independently hardware-verified in this project review; community provenance is separate'
    boundarytext = ', '.join(getattr(b, 'feature', '') for b in boundaries)
    if boundarytext:
        missing.append('Acquisition boundary keys still registered: ' + boundarytext + '; raw source notes in JSON may be stale where new pure helpers exist; use corrected row distinctions')
    if sku == 'H5129':
        bucket = 'DISPUTED_SENSOR_MAPPING'
    elif sku in ('H5109', 'H5310'):
        bucket = 'PARSER_INGEST_ONLY'
    elif sku in APPLIANCE_MODELS:
        bucket = 'WIRED_PLUG_OR_APPLIANCE'
    elif sku in SENSOR.PASSIVE_SENSOR_MODELS:
        bucket = 'WIRED_PASSIVE_SENSOR'
    elif profile:
        bucket = 'CATALOGUE_BASIC_BLE' if str(_g(profile, 'support_quality')) == 'catalogue-derived' else 'EXPLICIT_BLE_LIGHT'
    elif cap_features is not None:
        bucket = 'LAN_DECLARATION_ONLY'
    elif sku in EXTRA and EXTRA[sku][0]:
        bucket = 'PURE_GRAMMAR_ONLY'
    else:
        bucket = 'NO_DEDICATED_LOCAL_REGISTRY'
    row = dict(sku=sku, product_name=names.get(sku) or 'Unnamed in extracted category product entries',
        apk_versions=', '.join(sorted(members[sku])),
        apk_asset_evidence=' | '.join(v + ':' + ','.join(sorted(files)) for v, files in sorted(members[sku].items())),
        implementation_bucket=bucket, registry_kind='; '.join(kind), ble_implemented='; '.join(ble),
        revision_gate=revision_note, lan_declared=lantext,
        cloud_coverage=cloud, remaining_work='; '.join(dict.fromkeys(missing)), hardware_verification=hardware,
        code_evidence=' | '.join(source) or 'No matching dedicated registry; see source-only boundary/APK assets')
    rows.append(row)
    details[sku] = {'row': row, 'declared_light_profile': declared_profile,
                    'unknown_identity_light_profile': resolved_profile,
                    'light_profile_used_for_row': profile,
                    'appliance_family': clean(family),
                    'appliance_features': sorted(appliance_features(sku)) if sku in APPLIANCE_MODELS else [],
                    'source_only_boundaries': clean(boundaries),
                    'lan_dependency_features': cap_features}

assert len(rows) == 664 and len({r['sku'] for r in rows}) == 664
counts = Counter(r['implementation_bucket'] for r in rows)
assert sum(counts.values()) == 664

with (OUT / 'Govee-v0.6.8-Device-Coverage.csv').open('w', newline='') as f:
    writer = csv.DictWriter(f, fieldnames=list(rows[0]))
    writer.writeheader()
    writer.writerows(rows)
(OUT / 'Govee-v0.6.8-Device-Coverage-Details.json').write_text(json.dumps(details, indent=2, ensure_ascii=False) + '\n')

intro = '''# Govee v0.6.8 — device-by-device APK-scoped coverage

Pinned integration commit: `''' + BASE_COMMIT + '''` (v0.6.8, manifest 0.6.8).
Regenerated December 13, 2026 from the v0.6.8 production registries joined to the
repo's APK census (docs/APK-SCOPE-INVENTORY.csv: 655 SKUs in 7.6.21, 662 in 7.7.10,
664 union), not README support claims. Product names are carried verbatim from the
v0.6.6 export: the census file has no product names and the raw APK asset trees are
not in this sandbox, so a fresh raw-APK re-export is still needed to re-derive names
and per-version asset file lists from the asset JSONs. LAN declarations use
govee-local-api 3.3.1 as inspected in HA 2026.12.0; the per-SKU LAN feature bits are
carried from the v0.6.6 export because the dependency is not installed in this
sandbox and is unchanged. No account, radio, HA startup or device calls were used
to generate this list.

## Read this first

This lists every one of the **664 unique SKUs** in the supplied 7.6.21/7.7.10 asset census exactly once. Product names are copied from APK category product entries; unnamed retail aliases stay unnamed rather than being guessed. A listing is not a protocol proof. Additional code-only products require an exact supplied APK reference before scope expansion. B5023 is excluded because supplied APK membership is unestablished.

**No row means fully supported.** Implemented means code is present; declared means a profile/dependency advertises it; pure/ingest-only means no complete acquisition path. Complete per-device APK feature parity has not been certified. The honest answer where no serializer/account/hardware evidence exists is UNKNOWN, not a fabricated yes/no. Fields absent from a profile are not assumed to exist in the device, nor assumed permanently unsupported.

Use the CSV to filter by bucket, SKU, missing work or transport. The JSON preserves exact light-profile flags/grammars, appliance family/gates and source-only boundary objects. This Markdown provides the same individual rows for reading.

### What changed vs v0.6.6 (all in code, all verified at v0.6.8 head)

- V066-R1 FIXED: LAN binding/raw-send goes via lan_controller_compat.py; no direct `._transports` dereference in lan_coordinator.py. The 268 LAN rows no longer carry the R1 defect warning. A fresh unmodified real-HA lifecycle re-run is still outstanding as execution proof.
- V066-R2 FIXED: H7161/H7162 explicit voice volume/code zero is preserved (appliance_coordinator.py).
- V066-R3 FIXED: H5058 offline battery parser keeps valid[10] & 0x7F regardless of online status. H5058's blocker is now only live gateway acquisition.
- H6022's "LAN execution blocked by V066-R1" and H5089's "stale support docs" lines are corrected the same way (support docs reconciled in v0.6.7/0.6.8).
- New in v0.6.8 registries: H5901 gains a SOURCE_ONLY_BOUNDARY water_timer row (pure valve grammar; live session still absent). No new dedicated SKU registry expansion: bucket counts are unchanged from v0.6.6.
- Hardware verification is independent: H613E has historical RGB/white evidence; do not infer that all code or current version was retested. Other rows may cite community evidence but were not physically tested here.
- Cloud is optional: per-SKU Developer API support cannot be certified without its actual capability response. It is not a substitute for local device parity. Local-only policy applies to all rows.
- Phone-only audio/video DSP and app UI/social/editor work are excluded. On-device microphone modes, stored scenes/palettes and hardware settings are not excluded merely because the app configures them.

## Implementation buckets (not supported-device totals)

'''
lines = [intro] + ['- ' + k + ': ' + str(v) + '\n' for k, v in sorted(counts.items())]
lines += ['\n## Finish-work instructions\n\nFor each row, resolve the explicit remaining work using the supplied APK Java/smali and community sources. For generic/basic or no-registry rows, first identify which APK device functions and transports actually apply; do not blindly assign sibling frames or demand features absent from the hardware. Track exact serializer/caller, live acquisition/entity wiring, fixture tests and physical verification separately. Use shared-family batches. Do not close unknown or blocked items as completed. See the full v0.6.6 review and the v0.6.8 reconciliation note for reproduced defects and evidence logs.\n\n## Individual devices\n\n']
for row in rows:
    lines += ['### ' + row['sku'] + ' — ' + row['product_name'] + '\n\n',
      '- APK: ' + row['apk_asset_evidence'] + '\n',
      '- Implementation bucket: ' + row['implementation_bucket'] + '\n',
      '- BLE/local code present: ' + row['ble_implemented'] + '\n',
      '- Revision gate: ' + row['revision_gate'] + '\n',
      '- LAN: ' + row['lan_declared'] + '\n',
      '- Cloud: ' + row['cloud_coverage'] + '\n',
      '- Still to finish/establish: ' + row['remaining_work'] + '\n',
      '- Hardware evidence: ' + row['hardware_verification'] + '\n',
      '- Code references: ' + row['code_evidence'] + '\n\n']
(OUT / 'Govee-v0.6.8-Device-by-Device-Coverage.md').write_text(''.join(lines))

# ------------------------------------------------------------- diff report
changed_rows = 0
changed_cells = Counter()
cell_changes = []
for r in rows:
    old = old_rows[r['sku']]
    diffs = []
    for k in r:
        if r[k] != old[k]:
            diffs.append(k)
            changed_cells[k] += 1
    if diffs:
        changed_rows += 1
        cell_changes.append((r['sku'], diffs))
print(json.dumps({'rows': len(rows), 'buckets': dict(sorted(counts.items())),
                  'base_commit': BASE_SHORT, 'changed_rows': changed_rows,
                  'changed_cells': dict(changed_cells)}, indent=2))
print(json.dumps({'cell_changes': cell_changes}, indent=2)[:4000])
