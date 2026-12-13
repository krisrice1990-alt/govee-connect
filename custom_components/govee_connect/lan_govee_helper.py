"""
Govee generic helpers.

GoveeHelper - scene catalogue cache, parsing, and effect list building.

Scene frames are built by ``lan_ptreal_protocol`` (the evidenced ptReal
encoder): a scene with a parameter blob becomes 0xA3 parameter frames
plus the activation frame, and a parameter-less scene is the single
activation frame.  Parameter-less scenes are real library entries and
must not be dropped.  Music modes are not built here: LAN music
acceptance is per-model evidence.  The one evidenced model, H6022
(dvdavd BLE captures), is wired in the LAN coordinator via
``lan_h6022_protocol``; every other LAN model stays music-off.

Internet rule (explicit, no surprises): loading scenes NEVER uses the
network by default.  ``load_model_scenes`` / ``build_model_effect_list``
read only the on-disk cache under
``{config_dir}/.storage/govee_connect/{model}.json``; with no cache (or
a corrupt one) they return an empty scene list so basic local LAN
control still works offline and scenes are simply unavailable.  The
catalogue is downloaded from app2.govee.com only when the user
explicitly triggers it -- ``refresh_model_scenes`` (wired to the LAN
entry's "Download/refresh scene library now" option) or an explicit
``allow_download=True`` / ``refresh=True`` argument.  A failed refresh
leaves any existing cache untouched.
"""

from __future__ import annotations

import base64
import binascii
from dataclasses import dataclass
import json
import logging
from pathlib import Path
import re
from typing import Any, cast

import requests

from .lan_ptreal_protocol import encode_commands, scene_code_frames

_LOGGER = logging.getLogger(__name__)

_GOVEE_SCENE_DOWNLOAD_TIMEOUT: int = 10  # seconds for scene data HTTP requests
_GOVEE_APP_VERSION: str = "6.5.02"
_MODEL_PATTERN = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_-]*$")

# Option key for the LAN entry's explicit scene-library refresh trigger
# (config_flow LAN options).  One-shot: stored False after use.
CONF_DOWNLOAD_SCENE_LIBRARY = "download_scene_library"


@dataclass(frozen=True, slots=True)
class SceneCatalogueState:
    """Cache state for one model's scene catalogue (no network)."""

    model: str
    cached: bool
    scene_count: int
    selectable_count: int

    @property
    def scenes_available(self) -> bool:
        return self.selectable_count > 0


class GoveeHelper:
    """Generic Govee helpers: scene cache, parsing, effect list building."""

    @staticmethod
    def _cache_path(model: str, config_dir: str) -> Path:
        if not _MODEL_PATTERN.fullmatch(model or ""):
            raise ValueError(f"invalid Govee model for scene cache: {model!r}")
        return Path(config_dir) / ".storage" / "govee_connect" / f"{model}.json"

    @staticmethod
    def build_ptreal_cmds(scene_code: int, scence_param: str) -> list[str]:
        """Encode a scene into base64 ptReal frames via lan_ptreal_protocol.

        ``scence_param`` is the library's base64 parameter blob; an empty
        string is a parameter-less (firmware) scene and yields just the
        activation frame ``33 05 04 <code lo> <code hi> ...``.
        """
        if scence_param:
            try:
                payload = base64.b64decode(scence_param, validate=True)
            except (binascii.Error, ValueError) as err:
                raise ValueError(
                    "scene parameter is not valid base64"
                ) from err
        else:
            payload = b""
        return encode_commands(scene_code_frames(scene_code, payload))

    @staticmethod
    def parse_api_scene_response(model: str, data: dict[str, Any]) -> list[dict[str, Any]]:
        """Parse a Govee API response into the flat scene list format,
        selecting the model-specific specialEffect scenceParam where available.

        Model gating is preserved exactly: a ``specialEffect`` parameter
        blob is used only when ``model`` is in its ``supportSku`` list;
        otherwise the scene's base ``scenceParam`` applies.  A scene
        whose applicable parameter is empty is parameter-less, not
        invalid -- it is kept with its single activation frame.

        A structurally malformed response raises ValueError (callers
        that load from cache treat that as "no usable scenes", and an
        explicit refresh surfaces it instead of caching garbage).
        """
        try:
            categories = data["data"]["categories"]
        except (KeyError, TypeError) as err:
            raise ValueError("scene library response has no categories") from err
        if not isinstance(categories, list):
            raise ValueError("scene library categories is not a list")
        scenes: list[dict[str, Any]] = []
        for cat in categories:
            if not isinstance(cat, dict):
                continue
            cat_name: str = cat.get("categoryName", "")
            for scene in cat.get("scenes", []):
                if not isinstance(scene, dict):
                    continue
                for effect in scene.get("lightEffects", []):
                    if not isinstance(effect, dict) or "sceneCode" not in effect:
                        continue
                    code: int = effect["sceneCode"]
                    param: str = effect.get("scenceParam", "") or ""
                    for spe in effect.get("specialEffect", []):
                        if isinstance(spe, dict) and model in spe.get("supportSku", []):
                            param = spe.get("scenceParam", "") or ""
                            break
                    try:
                        # Scene code 0 carries no activation frame in the
                        # existing library format; keep it unselectable
                        # rather than inventing a code-0 scene.
                        ptreal = (
                            GoveeHelper.build_ptreal_cmds(code, param)
                            if code != 0 else []
                        )
                    except ValueError:
                        _LOGGER.warning(
                            "Skipping scene %r for %s: unusable scene "
                            "parameter", scene.get("sceneName"), model,
                        )
                        continue
                    scenes.append({
                        "category": cat_name,
                        "scene_name": scene.get("sceneName", ""),
                        "scene_id": scene.get("sceneId", 0),
                        "scene_code": code,
                        "scence_param": param,
                        "ptreal_cmds": ptreal,
                    })
        return scenes

    @staticmethod
    def download_model_scenes(model: str, config_dir: str) -> list[dict[str, Any]]:
        """Explicitly download the scene catalogue and cache it.

        This is the ONLY network path in this module, and it runs only
        on an explicit user trigger (see module docstring).  The
        response is parsed and validated before anything is written,
        and the cache file is replaced atomically, so a failed or
        malformed download never destroys a working cache.  Raises on
        network/HTTP/parse failure so the triggering UI can surface it.
        """
        json_path = GoveeHelper._cache_path(model, config_dir)
        url = f"https://app2.govee.com/appsku/v1/light-effect-libraries?sku={model}"
        headers = {
            "AppVersion": _GOVEE_APP_VERSION,
            "User-Agent": (
                f"GoveeHome/{_GOVEE_APP_VERSION} "
                "(com.ihoment.GoVeeSensor; build:2; iOS 16.5.0) Alamofire/5.6.4"
            ),
        }
        _LOGGER.info(
            "Downloading scene library for %s (explicit user refresh)", model
        )
        resp = requests.get(url, headers=headers, timeout=_GOVEE_SCENE_DOWNLOAD_TIMEOUT)
        resp.raise_for_status()
        # Validate first: a malformed body must not poison the cache.
        scenes = GoveeHelper.parse_api_scene_response(model, resp.json())
        json_path.parent.mkdir(parents=True, exist_ok=True)
        tmp_path = json_path.with_suffix(".json.tmp")
        tmp_path.write_text(resp.text)
        tmp_path.replace(json_path)
        _LOGGER.info("Saved scene library for %s to %s", model, json_path)
        return scenes

    @staticmethod
    def refresh_model_scenes(model: str, config_dir: str) -> list[dict[str, Any]]:
        """User-triggered catalogue refresh (alias of the download)."""
        return GoveeHelper.download_model_scenes(model, config_dir)

    @staticmethod
    def _load_cached_scenes(model: str, config_dir: str) -> list[dict[str, Any]] | None:
        """Scenes from the on-disk cache, or None if absent/unusable.

        Never touches the network and never raises for a missing,
        corrupt or unrecognised cache file -- offline cold start must
        degrade to "scenes unavailable", not crash or hang.
        """
        json_path = GoveeHelper._cache_path(model, config_dir)
        if not json_path.exists():
            return None
        try:
            data: Any = json.loads(json_path.read_text())
        except (OSError, ValueError) as err:
            _LOGGER.warning(
                "Scene cache %s is unreadable (%s); scenes unavailable "
                "until the library is refreshed from the device options",
                json_path, err,
            )
            return None
        if isinstance(data, list):
            _LOGGER.debug("Loaded flat scene data from %s", json_path)
            scenes = cast("list[dict[str, Any]]", [
                scene for scene in data if isinstance(scene, dict)
            ])
            for scene in scenes:
                if not scene.get("ptreal_cmds") and scene.get("scene_code"):
                    try:
                        scene["ptreal_cmds"] = GoveeHelper.build_ptreal_cmds(
                            int(scene["scene_code"]),
                            scene.get("scence_param", "") or "",
                        )
                    except ValueError:
                        _LOGGER.warning(
                            "Cached scene %r for %s has an unusable "
                            "scene parameter; leaving it unselectable",
                            scene.get("scene_name"), model,
                        )
            return scenes
        if isinstance(data, dict) and "data" in data:
            _LOGGER.debug("Loaded raw API scene data from %s; parsing", json_path)
            try:
                return GoveeHelper.parse_api_scene_response(
                    model, cast("dict[str, Any]", data)
                )
            except ValueError as err:
                _LOGGER.warning(
                    "Cached scene library for %s is malformed (%s); "
                    "scenes unavailable until refreshed", model, err,
                )
                return None
        _LOGGER.warning(
            "Unrecognised scene cache format in %s; scenes unavailable "
            "until the library is refreshed from the device options",
            json_path,
        )
        return None

    @staticmethod
    def load_model_scenes(
        model: str,
        config_dir: str,
        *,
        allow_download: bool = False,
    ) -> list[dict[str, Any]]:
        """Load scenes from cache; download only if explicitly allowed.

        Default (``allow_download=False``) is cache-only: no cache, a
        corrupt cache, or no internet all yield ``[]`` -- basic local
        control is unaffected and scenes are simply unavailable.
        ``allow_download=True`` is an explicit opt-in (user enabled/
        triggered a refresh) and may raise on download failure.
        """
        cached = GoveeHelper._load_cached_scenes(model, config_dir)
        if cached is not None:
            return cached
        if not allow_download:
            _LOGGER.info(
                "No cached scene library for %s; scenes unavailable. "
                "Download it from the device options "
                "('Download/refresh scene library now') -- local "
                "control works without it", model,
            )
            return []
        return GoveeHelper.download_model_scenes(model, config_dir)

    @staticmethod
    def scene_catalogue_state(model: str, config_dir: str) -> SceneCatalogueState:
        """Cache-only catalogue state for diagnostics/UI (no network)."""
        cached = GoveeHelper._load_cached_scenes(model, config_dir)
        if cached is None:
            return SceneCatalogueState(model, False, 0, 0)
        selectable = sum(1 for scene in cached if scene.get("ptreal_cmds"))
        return SceneCatalogueState(model, True, len(cached), selectable)

    @staticmethod
    def build_model_effect_list(
        model: str,
        config_dir: str,
        *,
        allow_download: bool = False,
        refresh: bool = False,
    ) -> tuple[list[dict[str, Any]], dict[str, int], list[str]]:
        """Load and return *(scenes_data, effect_map, effect_list)* for *model*.

        Cache-only by default (see ``load_model_scenes``): offline
        cold start with no cache returns empty scenes/effects, never
        a download, crash or hang.  ``refresh=True`` is the explicit
        user-triggered download; if it fails, any existing cache is
        used instead and the failure is logged, so a refresh attempt
        cannot break a working offline setup.  Only scenes with
        actual ptReal frames are selectable (parameter-less scenes
        included).  No music pseudo-effects are appended here (H6022 music
        is added by the LAN coordinator, gated to that SKU).
        """
        if refresh:
            try:
                scenes = GoveeHelper.refresh_model_scenes(model, config_dir)
            except Exception as err:  # noqa: BLE001 - refresh must not break local control
                _LOGGER.warning(
                    "Scene library refresh for %s failed (%s); using "
                    "cached scenes if any", model, err,
                )
                scenes = GoveeHelper.load_model_scenes(model, config_dir)
        else:
            scenes = GoveeHelper.load_model_scenes(
                model, config_dir, allow_download=allow_download
            )
        effect_map: dict[str, int] = {}
        effect_list: list[str] = []
        for idx, scene in enumerate(scenes):
            if not scene.get("ptreal_cmds"):
                continue
            name = scene["category"] + " - " + scene["scene_name"]
            unique_name = name
            counter = 2
            while unique_name in effect_map:
                unique_name = f"{name} ({counter})"
                counter += 1
            effect_map[unique_name] = idx
            effect_list.append(unique_name)
        _LOGGER.debug("Loaded %d effects for model %s", len(effect_list), model)
        return scenes, effect_map, effect_list
