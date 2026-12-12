"""
Govee generic helpers.

GoveeHelper - scene download, parsing, and effect list building.

Scene frames are built by ``lan_ptreal_protocol`` (the evidenced ptReal
encoder): a scene with a parameter blob becomes 0xA3 parameter frames
plus the activation frame, and a parameter-less scene is the single
activation frame.  Parameter-less scenes are real library entries and
must not be dropped.  Music modes are deliberately not built here:
which models accept a music frame over LAN is per-model capability
evidence this helper does not have, so music stays gated off in the
LAN coordinator (``supports_music_modes`` is False) rather than being
offered as a pseudo-effect.
"""

from __future__ import annotations

import base64
import binascii
import json
import logging
from pathlib import Path
from typing import Any, cast

import requests

from .lan_ptreal_protocol import encode_commands, scene_code_frames

_LOGGER = logging.getLogger(__name__)

_GOVEE_SCENE_DOWNLOAD_TIMEOUT: int = 10  # seconds for scene data HTTP requests
_GOVEE_APP_VERSION: str = "6.5.02"


class GoveeHelper:
    """Generic Govee helpers: scene download, parsing, and effect list building."""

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
        """
        scenes: list[dict[str, Any]] = []
        for cat in data["data"]["categories"]:
            cat_name: str = cat["categoryName"]
            for scene in cat["scenes"]:
                for effect in scene["lightEffects"]:
                    code: int = effect["sceneCode"]
                    param: str = effect.get("scenceParam", "") or ""
                    for spe in effect.get("specialEffect", []):
                        if model in spe.get("supportSku", []):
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
                        "scene_name": scene["sceneName"],
                        "scene_id": scene["sceneId"],
                        "scene_code": code,
                        "scence_param": param,
                        "ptreal_cmds": ptreal,
                    })
        return scenes

    @staticmethod
    def download_model_scenes(model: str, config_dir: str) -> list[dict[str, Any]]:
        """Download scene data from Govee's public light-effect-library endpoint,
        save it to {config_dir}/.storage/govee_connect/{model}.json, and return parsed scenes."""
        url = f"https://app2.govee.com/appsku/v1/light-effect-libraries?sku={model}"
        headers = {
            "AppVersion": _GOVEE_APP_VERSION,
            "User-Agent": (
                f"GoveeHome/{_GOVEE_APP_VERSION} "
                "(com.ihoment.GoVeeSensor; build:2; iOS 16.5.0) Alamofire/5.6.4"
            ),
        }
        _LOGGER.info("Downloading scene data for %s from Govee API", model)
        resp = requests.get(url, headers=headers, timeout=_GOVEE_SCENE_DOWNLOAD_TIMEOUT)
        resp.raise_for_status()
        store_dir = Path(config_dir) / ".storage" / "govee_connect"
        store_dir.mkdir(parents=True, exist_ok=True)
        json_path = store_dir / f"{model}.json"
        json_path.write_text(resp.text)
        _LOGGER.info("Saved scene data for %s to %s", model, json_path)
        return GoveeHelper.parse_api_scene_response(model, resp.json())

    @staticmethod
    def load_model_scenes(model: str, config_dir: str) -> list[dict[str, Any]]:
        """Load scenes from .storage/govee_connect/{model}.json, or download if not present.

        A cached file (raw API response or flat scene list) is used
        as-is with no network access, so cached scenes keep working
        offline.  Flat cache entries written before parameter-less
        scenes were wired up may lack ``ptreal_cmds``; those are
        rebuilt locally from their stored scene code/parameter.
        """
        json_path = Path(config_dir) / ".storage" / "govee_connect" / f"{model}.json"
        if json_path.exists():
            data: Any = json.loads(json_path.read_text())
            if isinstance(data, list):
                _LOGGER.debug("Loaded flat scene data from %s", json_path)
                scenes = cast("list[dict[str, Any]]", data)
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
                return GoveeHelper.parse_api_scene_response(model, cast("dict[str, Any]", data))
            _LOGGER.debug("Unrecognised format in %s; downloading fresh data", json_path)
        else:
            _LOGGER.debug("No scene file for %s; downloading from Govee API", model)
        return GoveeHelper.download_model_scenes(model, config_dir)

    @staticmethod
    def build_model_effect_list(
        model: str,
        config_dir: str,
    ) -> tuple[list[dict[str, Any]], dict[str, int], list[str]]:
        """Load and return *(scenes_data, effect_map, effect_list)* for *model*.

        Only scenes with actual ptReal frames are selectable (this now
        includes parameter-less scenes, whose single activation frame
        is a real command).  No music pseudo-effects are appended:
        LAN music acceptance is model-gated elsewhere and not proven
        for this path.
        """
        scenes = GoveeHelper.load_model_scenes(model, config_dir)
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
