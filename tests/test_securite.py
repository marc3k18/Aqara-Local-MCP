"""Tests sans réseau : configuration, protection HTTP, garde-fous d'écriture."""

import asyncio

import pytest

from aqara_local_mcp import catalogue
from aqara_local_mcp.config import Settings, _parse_hubs
from aqara_local_mcp.security import GuardMiddleware, RedactingFilter, generate_token
from aqara_local_mcp.service import AqaraLocal, DeviceInfo, WriteRefused


def _settings(**over):
    base = dict(
        email="a@b.c", password="secret-pass", region="US", hubs=_parse_hubs(["lumi1.aa=10.0.0.2"]),
        state_dir=__import__("pathlib").Path("/tmp/aqara-test"), phone_id="X",
        allow_write=False, allow_sensitive=False, write_allowlist=[], port_scan=False,
        http_host="127.0.0.1", http_port=8790, http_token="t" * 43,
    )
    base.update(over)
    return Settings(**base)


def _device(model="lumi.plug.maus01", cats=("Plug",)):
    return DeviceInfo(did="lumi.1", name="Prise", model=model, room="", categories=list(cats),
                      parent="lumi1.aa", online=True, firmware="")


def test_parse_hubs():
    hubs = _parse_hubs(["lumi1.aa=192.168.1.5:4000", "lumi1.bb=192.168.1.6"])
    assert hubs[0].port == 4000 and hubs[1].port is None
    with pytest.raises(ValueError):
        _parse_hubs(["lumi1.aa=pas-une-ip"])


def test_ecriture_refusee_par_defaut():
    svc = AqaraLocal(_settings())
    with pytest.raises(WriteRefused):
        svc.check_write(_device(), {"known": True, "writable": True})


def test_appareil_sensible_demande_le_second_interrupteur():
    svc = AqaraLocal(_settings(allow_write=True))
    lock = _device(model="lumi.lock.aus001", cats=("Door Lock",))
    valve = _device(model="lumi.valve.agl001", cats=("Other",))
    for dev in (lock, valve):
        assert dev.sensitive
        with pytest.raises(WriteRefused):
            svc.check_write(dev, {"known": True, "writable": True})
    AqaraLocal(_settings(allow_write=True, allow_sensitive=True)).check_write(lock, {"known": True, "writable": True})


def test_liste_blanche_et_lecture_seule():
    svc = AqaraLocal(_settings(allow_write=True, write_allowlist=["lumi.autre"]))
    with pytest.raises(WriteRefused):
        svc.check_write(_device(), {"known": True, "writable": True})
    svc = AqaraLocal(_settings(allow_write=True))
    with pytest.raises(WriteRefused):
        svc.check_write(_device(), {"known": True, "writable": False, "name": "Power"})
    svc.check_write(_device(), {"known": True, "writable": True})


def test_catalogue():
    assert catalogue.canonical("2.132.32920.1") == "2.132.32920"
    meta = catalogue.describe("lumi.plug.maus01", "2.132.32920.1")
    assert meta["trait_code"] == "OnOff" and meta["writable"]
    assert catalogue.label_value(meta, "1") == "on (1)"


def test_masquage_des_secrets():
    import logging
    f = RedactingFilter("secret-pass")
    f.add("jeton-de-session-123")
    rec = logging.LogRecord("x", logging.INFO, "", 0, "pw=%s tok=%s", ("secret-pass", "jeton-de-session-123"), None)
    f.filter(rec)
    assert "secret-pass" not in rec.getMessage() and "jeton" not in rec.getMessage()


def _call(app, headers, client=("10.0.0.9", 1234)):
    sent = []

    async def receive():
        return {"type": "http.request", "body": b"", "more_body": False}

    async def send(msg):
        sent.append(msg)

    scope = {"type": "http", "headers": headers, "client": client, "path": "/mcp", "method": "POST"}
    asyncio.run(app(scope, receive, send))
    return sent[0]["status"]


def test_garde_http():
    async def inner(scope, receive, send):
        await send({"type": "http.response.start", "status": 200, "headers": []})
        await send({"type": "http.response.body", "body": b"ok"})

    token = generate_token()
    guard = GuardMiddleware(inner, token=token, allowed_ips=["10.0.0.9/32"])
    good = [(b"authorization", f"Bearer {token}".encode())]
    assert _call(guard, []) == 401
    assert _call(guard, [(b"authorization", b"Bearer mauvais")]) == 401
    assert _call(guard, good) == 200
    assert _call(guard, good, client=("10.0.0.10", 1)) == 403
    with pytest.raises(ValueError):
        GuardMiddleware(inner, token="", allowed_ips=[])
