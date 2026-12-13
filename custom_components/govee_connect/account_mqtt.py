"""Optional account-MQTT bootstrap/session (CLOUD, opt-in).

Evidence: uncle AI APK investigation 2026-12-13, section
"Optional account MQTT: six requested prerequisites traced", and
the extracted 7.6.21 sources ``com.govee.iot`` (IotController,
core/IotMqttOperation, model/MqttConfig, net/IMqttNet,
msg/MsgParserV0-V2 + MsgResultV0-V2), ``base2home.iot``
(AbsCmdRead/AbsCmdWrite/Read/Write), ``base2home.UrlConstants``,
``base2home.account.net`` (IAccountNet, IotCertificateResponse,
IotRequest/IotResponse) and the AWS SDK manager defaults.
Packet hashes verified against SHA256SUMS.json.  No account was
accessed; all facts are APK code.

Traced session facts:

* Certificate bootstrap: ``GET app/v1/account/iot/key``
  (IMqttNet.getIotCertification, the call IotMqttOperation
  actually makes) returns ``data.certificatePem/privateKey/
  endpoint``.  The endpoint is dynamic/account-issued -- never a
  universal host to hardcode.  (IAccountNet also declares
  ``POST bff-app/v1/account-client/iot-key`` with
  @EncryptDecrypt; recorded, not used by the MQTT operation.)
* Account topic: ``POST account/rest/account/v1/iot`` with an
  IotRequest(transaction) body returns ``accountTopic`` (+ opaque
  A/B); IotMqttOperation subscribes that exact topic.  Per-device
  publish topics are supplied per device (UrlConstants
  ``device/rest/devices/v1/appDeviceTopic`` is the lookup path);
  a publish topic is never guessed from the account id.
* Login is ``POST bff-app/v2/account/login`` with
  @EncryptDecrypt middleware -- plain password JSON is NOT
  assumed, so this module contains no login/password handling at
  all.  A caller that has already authenticated through the real
  middleware supplies account id/topic/token; credentials are
  held in memory only, redacted in reprs, never logged and never
  stored by this module (existing config-entry patterns own any
  persistence decision, and none is wired yet).
* Session: client id ``AP/{accountId}/a_{app-device-UUID}``,
  mutual TLS to the issued endpoint on port 8883
  (AWSIotMqttManager.connect(KeyStore) default), publish and
  subscribe QoS 0, SDK auto-reconnect disabled (the app owns
  retry: 5 s / 10 s delays, disconnect after the attempt counter
  reaches 8; resubscribe retries capped at 20), keepalive 300 s
  SDK default unless overridden.
* Envelope: outer ``{"msg": {...}}``; read type 0 / write type 1,
  origin 32, fields transaction/accountTopic/cmd/cmdVersion and
  optional data (AbsCmdRead/AbsCmdWrite).  Inbound parsing is
  version-specific (MsgParserV0 unwraps ``msg`` as a JSON string
  with string cmdVersion/data; V1/V2 parse the whole document,
  V2 adding pactType/pactCode).  ``op.command`` alone is not a
  universal envelope.

Policy: this lane is CLOUD, explicitly opt-in and default-off.
``local_only`` connection preference refuses it outright.  The
transport (real MQTT/TLS) and the authenticated HTTP caller are
injected; this module opens no socket and is fake-transport
tested.  No production caller supplies either yet, because
accepting account credentials is a scope decision for the
config flow -- the builders/parsers/session machine are ready
for that decision, and H5192/H5194 ptReal frames can then ride
``build_ptreal_data`` + the write envelope with a caller-supplied
cmdVersion (the ptReal cmdVersion is not pinned by the packet
and is never invented here).
"""

from __future__ import annotations

import asyncio
import json
import logging
from collections.abc import Awaitable, Callable, Mapping
from dataclasses import dataclass, field
from enum import StrEnum
from typing import Any, Protocol

__all__ = [
    "CERTIFICATE_PATH",
    "CERTIFICATE_PATH_ALT",
    "ACCOUNT_TOPIC_PATH",
    "APP_DEVICE_TOPIC_PATH",
    "LOGIN_PATH",
    "TLS_PORT",
    "QOS",
    "KEEPALIVE_SECONDS",
    "ORIGIN",
    "RETRY_DELAYS_SECONDS",
    "MAX_RESUBSCRIBE_ATTEMPTS",
    "AccountMqttError",
    "AccountMqttRefusedError",
    "CertificateMaterial",
    "AccountTopicMaterial",
    "AccountMqttConfig",
    "SessionSettings",
    "SessionState",
    "InboundMessage",
    "build_client_id",
    "parse_certificate_response",
    "parse_account_topic_response",
    "build_read_message",
    "build_write_message",
    "build_ptreal_data",
    "parse_inbound_message",
    "AccountMqttSession",
]

_LOGGER = logging.getLogger(__name__)

CERTIFICATE_PATH = "app/v1/account/iot/key"  # GET, IMqttNet
CERTIFICATE_PATH_ALT = "bff-app/v1/account-client/iot-key"  # POST @EncryptDecrypt
ACCOUNT_TOPIC_PATH = "account/rest/account/v1/iot"  # POST
APP_DEVICE_TOPIC_PATH = "device/rest/devices/v1/appDeviceTopic"
LOGIN_PATH = "bff-app/v2/account/login"  # @EncryptDecrypt; not implemented
TLS_PORT = 8883
QOS = 0
KEEPALIVE_SECONDS = 300
ORIGIN = 32
# IotMqttOperation.handleDisconnectedEvent: attempt 2 -> 5 s,
# later attempts -> 10 s (5 s for the first branch), give up and
# disconnect when the counter reaches 8.
RETRY_DELAYS_SECONDS = (5.0, 10.0)
MAX_DISCONNECT_ATTEMPTS = 8
MAX_RESUBSCRIBE_ATTEMPTS = 20


class AccountMqttError(RuntimeError):
    """Bootstrap/session operation attempted and failed."""


class AccountMqttRefusedError(AccountMqttError):
    """Refused before any network-shaped call (opt-in/policy)."""


def _redacted(value: str | None) -> str:
    return "<redacted>" if value else "<empty>"


@dataclass(frozen=True, slots=True)
class CertificateMaterial:
    """Issued mutual-TLS material; repr never shows secrets."""

    certificate_pem: str
    private_key: str
    endpoint: str

    def __repr__(self) -> str:  # noqa: D105
        return (
            "CertificateMaterial(certificate_pem=<redacted>, "
            "private_key=<redacted>, endpoint=<redacted>)"
        )


@dataclass(frozen=True, slots=True)
class AccountTopicMaterial:
    account_topic: str
    opaque_a: str | None = None
    opaque_b: str | None = None

    def __repr__(self) -> str:  # noqa: D105
        return "AccountTopicMaterial(account_topic=<redacted>)"


@dataclass(frozen=True, slots=True)
class AccountMqttConfig:
    """MqttConfig equivalent: accountId/topic/token/C/D/E.

    C=certificatePem, D=privateKey, E=endpoint (IotMqttOperation
    mapping).  ``is_had_token`` preserves the APK quirk: it checks
    the email field, not the token.
    """

    account_id: int
    account_topic: str
    token: str
    certificate_pem: str
    private_key: str
    endpoint: str
    email: str | None = None

    @property
    def is_had_token(self) -> bool:
        return bool(self.email)

    def __repr__(self) -> str:  # noqa: D105
        return (
            f"AccountMqttConfig(account_id={self.account_id}, "
            "account_topic=<redacted>, token=<redacted>, "
            "certificate_pem=<redacted>, private_key=<redacted>, "
            "endpoint=<redacted>, email=<redacted>)"
        )


@dataclass(frozen=True, slots=True)
class SessionSettings:
    client_id: str
    endpoint: str
    port: int = TLS_PORT
    qos: int = QOS
    keepalive_seconds: int = KEEPALIVE_SECONDS
    auto_reconnect: bool = False  # app owns retry (IotController)
    mutual_tls: bool = True

    def __repr__(self) -> str:  # noqa: D105
        return (
            f"SessionSettings(client_id=<redacted>, "
            f"endpoint=<redacted>, port={self.port}, qos={self.qos}, "
            f"keepalive_seconds={self.keepalive_seconds}, "
            f"auto_reconnect={self.auto_reconnect}, "
            f"mutual_tls={self.mutual_tls})"
        )


def build_client_id(account_id: int, device_uuid: str) -> str:
    """``AP/{accountId}/a_{app-device-UUID}`` (IotController)."""
    if not isinstance(account_id, int) or isinstance(account_id, bool):
        raise ValueError("account_id must be an int")
    uuid = device_uuid.strip()
    if not uuid or "/" in uuid or any(c.isspace() for c in uuid):
        raise ValueError("device_uuid must be a single token")
    return f"AP/{account_id}/a_{uuid}"


def _require_str(mapping: Mapping[str, Any], key: str) -> str:
    value = mapping.get(key)
    if not isinstance(value, str) or not value.strip():
        raise AccountMqttError(f"bootstrap response missing {key}")
    return value


def parse_certificate_response(payload: Any) -> CertificateMaterial:
    """Parse GET app/v1/account/iot/key response material."""
    if not isinstance(payload, Mapping):
        raise AccountMqttError("certificate response is not an object")
    data = payload.get("data", payload)
    if not isinstance(data, Mapping):
        raise AccountMqttError("certificate response data is not an object")
    endpoint = _require_str(data, "endpoint").strip()
    if "://" in endpoint or "/" in endpoint or any(
        c.isspace() for c in endpoint
    ):
        raise AccountMqttError("issued endpoint is not a bare host")
    return CertificateMaterial(
        certificate_pem=_require_str(data, "certificatePem"),
        private_key=_require_str(data, "privateKey"),
        endpoint=endpoint,
    )


def parse_account_topic_response(payload: Any) -> AccountTopicMaterial:
    """Parse POST account/rest/account/v1/iot response material."""
    if not isinstance(payload, Mapping):
        raise AccountMqttError("account-topic response is not an object")
    data = payload.get("data", payload)
    if not isinstance(data, Mapping):
        raise AccountMqttError("account-topic data is not an object")
    topic = _require_str(data, "accountTopic").strip()
    if any(c.isspace() for c in topic):
        raise AccountMqttError("account topic contains whitespace")
    a, b = data.get("A"), data.get("B")
    return AccountTopicMaterial(
        account_topic=topic,
        opaque_a=a if isinstance(a, str) else None,
        opaque_b=b if isinstance(b, str) else None,
    )


def _envelope(
    *,
    msg_type: int,
    transaction: str,
    account_topic: str,
    cmd: str,
    cmd_version: int,
    data: Any,
) -> dict[str, Any]:
    if not transaction or not account_topic or not cmd:
        raise ValueError("transaction/account_topic/cmd are required")
    msg: dict[str, Any] = {
        "transaction": transaction,
        "accountTopic": account_topic,
        "cmd": cmd,
        "cmdVersion": cmd_version,
        "type": msg_type,
        "origin": ORIGIN,
    }
    if data is not None:
        msg["data"] = data
    return {"msg": msg}


def build_read_message(
    transaction: str,
    account_topic: str,
    cmd: str,
    cmd_version: int,
    data: Any = None,
) -> dict[str, Any]:
    """AbsCmdRead envelope (type 0, origin 32)."""
    return _envelope(
        msg_type=0, transaction=transaction, account_topic=account_topic,
        cmd=cmd, cmd_version=cmd_version, data=data,
    )


def build_write_message(
    transaction: str,
    account_topic: str,
    cmd: str,
    cmd_version: int,
    data: Any,
) -> dict[str, Any]:
    """AbsCmdWrite envelope (type 1, origin 32, concrete data)."""
    if data is None:
        raise ValueError("write envelope requires concrete AbsCmd data")
    return _envelope(
        msg_type=1, transaction=transaction, account_topic=account_topic,
        cmd=cmd, cmd_version=cmd_version, data=data,
    )


def build_ptreal_data(frames: Any) -> dict[str, Any]:
    """CmdPtReal data field: base64 command blocks.

    ``command`` is the traced CmdPtReal field; any AbsCmd base
    fields are the caller's to supply from its own evidence --
    they are not invented here.
    """
    from .meat_probe_protocol import encode_frame_base64

    blocks = [encode_frame_base64(bytes(frame)) for frame in frames]
    if not blocks:
        raise ValueError("ptReal data requires at least one frame")
    return {"command": blocks}


@dataclass(frozen=True, slots=True)
class InboundMessage:
    version: int  # MsgVersion ordinal 0/1/2
    sku: str | None
    device: str | None
    pro_type: int | None
    type: int | None
    cmd: str | None
    transaction: str | None
    cmd_version: Any = None
    data: Any = None
    pact_type: int | None = None
    pact_code: int | None = None
    raw: Mapping[str, Any] = field(default_factory=dict)

    @property
    def is_read(self) -> bool:
        return self.type == 0

    @property
    def key(self) -> str:
        return f"{self.sku}_{self.device}"


def parse_inbound_message(payload: Any, *, version: int) -> InboundMessage:
    """Version-specific inbound parse (MsgParserV0/V1/V2).

    The version is the caller's session fact (proType), never
    guessed from the payload shape.
    """
    if version not in (0, 1, 2):
        raise ValueError("MsgVersion must be 0, 1 or 2")
    if isinstance(payload, (str, bytes)):
        try:
            payload = json.loads(payload)
        except (ValueError, TypeError) as err:
            raise AccountMqttError("inbound message is not JSON") from err
    if not isinstance(payload, Mapping):
        raise AccountMqttError("inbound message is not an object")
    document: Mapping[str, Any] = payload
    if version == 0:
        inner = payload.get("msg")
        if isinstance(inner, str):
            try:
                inner = json.loads(inner)
            except ValueError as err:
                raise AccountMqttError("V0 msg is not JSON") from err
        if not isinstance(inner, Mapping):
            raise AccountMqttError("V0 message has no msg object")
        document = inner
    return InboundMessage(
        version=version,
        sku=document.get("sku") if isinstance(document.get("sku"), str) else None,
        device=(
            document.get("device")
            if isinstance(document.get("device"), str) else None
        ),
        pro_type=document.get("proType") if isinstance(document.get("proType"), int) else None,
        type=document.get("type") if isinstance(document.get("type"), int) else None,
        cmd=document.get("cmd") if isinstance(document.get("cmd"), str) else None,
        transaction=(
            document.get("transaction")
            if isinstance(document.get("transaction"), str) else None
        ),
        cmd_version=document.get("cmdVersion"),
        data=document.get("data"),
        pact_type=document.get("pactType") if version == 2 else None,
        pact_code=document.get("pactCode") if version == 2 else None,
        raw=dict(document),
    )


class SessionState(StrEnum):
    DISCONNECTED = "disconnected"
    BOOTSTRAPPING = "bootstrapping"
    CONNECTING = "connecting"
    CONNECTED = "connected"
    FAILED = "failed"


class _Transport(Protocol):
    async def connect(
        self, settings: SessionSettings, certificate_pem: str,
        private_key: str,
    ) -> None: ...
    async def subscribe(self, topic: str, qos: int) -> None: ...
    async def publish(self, topic: str, payload: str, qos: int) -> None: ...
    async def disconnect(self) -> None: ...


# Authenticated HTTP caller: (method, path, json_body) -> response
# mapping.  It owns auth headers/middleware; this module never
# sees a password and never logs the token it was configured with.
_HttpCall = Callable[[str, str, Mapping[str, Any] | None],
                     Awaitable[Mapping[str, Any]]]


class AccountMqttSession:
    """Opt-in, default-off account MQTT session state machine.

    ``transport`` performs real mutual-TLS MQTT; ``http`` performs
    already-authenticated bootstrap requests.  Both are injected
    so tests run against fakes and no socket opens here.
    """

    def __init__(
        self,
        config: AccountMqttConfig,
        transport: _Transport,
        *,
        device_uuid: str,
        http: _HttpCall | None = None,
        opted_in: bool = False,
        connection_preference: str = "automatic",
        sleep: Callable[[float], Awaitable[None]] = asyncio.sleep,
    ) -> None:
        self._config = config
        self._transport = transport
        self._http = http
        self._device_uuid = device_uuid
        self._opted_in = opted_in is True
        self._preference = connection_preference
        self._sleep = sleep
        self.state = SessionState.DISCONNECTED
        self.disconnect_attempts = 0
        self.resubscribe_attempts = 0
        self.subscribed_topic: str | None = None

    @property
    def opted_in(self) -> bool:
        return self._opted_in

    @property
    def settings(self) -> SessionSettings:
        return SessionSettings(
            client_id=build_client_id(
                self._config.account_id, self._device_uuid
            ),
            endpoint=self._config.endpoint,
        )

    def _require_allowed(self) -> None:
        if self._preference == "local_only":
            raise AccountMqttRefusedError(
                "account MQTT is cloud; local_only refuses it"
            )
        if not self._opted_in:
            raise AccountMqttRefusedError(
                "account MQTT is opt-in and default-off; "
                "no bootstrap or connection was attempted"
            )

    async def async_bootstrap(self, *, transaction: str) -> AccountMqttConfig:
        """Fetch certificate + account topic via injected HTTP.

        Order follows IotMqttOperation: missing topic reads the
        account topic, missing certificate fetches the dynamic
        certificate; both are fetched here so the returned config
        is complete.  Secrets stay in memory/redacted.
        """
        self._require_allowed()
        if self._http is None:
            raise AccountMqttRefusedError(
                "no authenticated HTTP caller supplied for bootstrap"
            )
        self.state = SessionState.BOOTSTRAPPING
        try:
            cert = parse_certificate_response(
                await self._http("GET", CERTIFICATE_PATH, None)
            )
            topic = parse_account_topic_response(
                await self._http(
                    "POST", ACCOUNT_TOPIC_PATH,
                    {"transaction": transaction},
                )
            )
        except Exception:
            self.state = SessionState.FAILED
            raise
        self._config = AccountMqttConfig(
            account_id=self._config.account_id,
            account_topic=topic.account_topic,
            token=self._config.token,
            certificate_pem=cert.certificate_pem,
            private_key=cert.private_key,
            endpoint=cert.endpoint,
            email=self._config.email,
        )
        self.state = SessionState.DISCONNECTED
        return self._config

    async def async_connect(self) -> None:
        """Connect mutual TLS, then subscribe the account topic."""
        self._require_allowed()
        if self.state is SessionState.CONNECTED:
            return
        if not self._config.account_topic:
            raise AccountMqttRefusedError(
                "account topic is empty; bootstrap first "
                "(app reads the account topic in this case)"
            )
        if not (
            self._config.certificate_pem
            and self._config.private_key
            and self._config.endpoint
        ):
            raise AccountMqttRefusedError(
                "certificate material incomplete; bootstrap first"
            )
        self.state = SessionState.CONNECTING
        try:
            await self._transport.connect(
                self.settings,
                self._config.certificate_pem,
                self._config.private_key,
            )
            await self._transport.subscribe(
                self._config.account_topic, QOS
            )
        except Exception:
            self.state = SessionState.FAILED
            raise
        self.subscribed_topic = self._config.account_topic
        self.disconnect_attempts = 0
        self.resubscribe_attempts = 0
        self.state = SessionState.CONNECTED

    async def async_publish(
        self, device_topic: str, message: Mapping[str, Any]
    ) -> None:
        """Publish one envelope to a supplied per-device topic."""
        self._require_allowed()
        if self.state is not SessionState.CONNECTED:
            raise AccountMqttRefusedError("account MQTT is not connected")
        if not device_topic or any(c.isspace() for c in device_topic):
            raise ValueError("device topic must be supplied per device")
        await self._transport.publish(
            device_topic, json.dumps(message, separators=(",", ":")), QOS
        )

    async def async_disconnect(self) -> None:
        if self.state is SessionState.DISCONNECTED:
            return
        try:
            await self._transport.disconnect()
        finally:
            self.state = SessionState.DISCONNECTED
            self.subscribed_topic = None

    async def async_handle_disconnected(self) -> bool:
        """App-owned retry after a drop; True if reconnected.

        Mirrors IotMqttOperation: SDK auto-reconnect stays off,
        delays 5 s then 10 s, and the session gives up
        (disconnects) when the attempt counter reaches 8.  No
        retry happens without opt-in / under local_only.
        """
        self._require_allowed()
        self.state = SessionState.DISCONNECTED
        self.subscribed_topic = None
        self.disconnect_attempts += 1
        if self.disconnect_attempts >= MAX_DISCONNECT_ATTEMPTS:
            await self.async_disconnect()
            self.disconnect_attempts = 0
            return False
        delay = RETRY_DELAYS_SECONDS[
            0 if self.disconnect_attempts <= 2 else 1
        ]
        await self._sleep(delay)
        await self.async_connect()
        return True

    async def async_handle_subscribe_result(self, success: bool) -> bool:
        """Resubscribe retry, capped at 20 (onEventSubscribe)."""
        if success:
            self.resubscribe_attempts = 0
            return True
        self.resubscribe_attempts += 1
        if self.resubscribe_attempts >= MAX_RESUBSCRIBE_ATTEMPTS:
            self.resubscribe_attempts = 0
            return False
        self._require_allowed()
        await self._transport.subscribe(self._config.account_topic, QOS)
        return True
