"""Updater: release parsing, channel choice, allowed addresses."""
from oilspill import update as upd

P = "https://github.com/FuchyBe/oil-spill-727/releases/download/"


def rel(tag, pre=False, asset="OilSpill727_setup.exe", digest="sha256:" + "a" * 64):
    return {"tag_name": tag, "prerelease": pre, "draft": False, "name": tag, "body": "notes",
            "assets": [{"name": asset, "size": 1000, "digest": digest, "browser_download_url": P + tag + "/" + asset}]}


def test_versions():
    assert upd.parse_version("v0.3.0-beta.2") < upd.parse_version("v0.3.0") < upd.parse_version("v0.3.1")
    assert upd.parse_version("nonsense") is None


def test_channels():
    rels = upd.parse_releases([rel("v0.2.0"), rel("v0.3.0-beta.1", pre=True)])
    assert upd.version_label(upd.pick_update(rels, "0.1.0", "release").version) == "0.2.0"
    assert upd.version_label(upd.pick_update(rels, "0.1.0", "beta").version) == "0.3.0-beta.1"
    assert upd.pick_update(rels, "0.2.0", "release") is None


def test_rejects_foreign_or_unsigned_assets():
    bad_url = rel("v0.4.0")
    bad_url["assets"][0]["browser_download_url"] = "https://evil.example/OilSpill727_setup.exe"
    no_sum = rel("v0.5.0", digest="")
    assert upd.parse_releases([bad_url, no_sum]) == []


def test_portable_asset():
    rels = upd.parse_releases([rel("v0.2.0", asset="OilSpill727_portable.zip")], asset=upd.ASSET_PORTABLE)
    assert rels and rels[0].url.endswith(".zip")


def test_url_allowed():
    assert upd.url_allowed("https://api.github.com/repos/FuchyBe/oil-spill-727/releases")
    assert upd.url_allowed("https://objects.githubusercontent.com/x")
    assert not upd.url_allowed("http://github.com/x")
    assert not upd.url_allowed("https://github.com.evil.example/x")


# ---- the whole path with a stand-in GitHub: check, download, checks before installing
import hashlib
import io
import json

import pytest


class _Resp(io.BytesIO):
    def __enter__(self):
        return self

    def __exit__(self, *a):
        self.close()


@pytest.fixture()
def github(tmp_path, monkeypatch):
    monkeypatch.setenv("OILSPILL_DATA", str(tmp_path))
    from oilspill import core
    exe = b"MZ" + b"x" * 5000
    state = {"exe": exe, "sha": hashlib.sha256(exe).hexdigest(), "tag": "v9.0.0-beta.1", "asked": []}

    def fake_open(url, ua, timeout=15):
        assert upd.url_allowed(url) and ua.startswith("oil-spill-727/")
        state["asked"].append(url)
        if url.startswith("https://api.github.com/repos/FuchyBe/oil-spill-727/releases"):
            r = rel(state["tag"], pre=True, digest="")
            r["assets"][0]["size"] = len(exe)
            r["assets"].append({"name": "OilSpill727_setup.exe.sha256", "size": 90,
                                "browser_download_url": P + state["tag"] + "/OilSpill727_setup.exe.sha256"})
            return _Resp(json.dumps([r, rel("v0.0.1")]).encode())
        return _Resp((state["sha"] + "  OilSpill727_setup.exe\n").encode() if url.endswith(".sha256") else state["exe"])
    monkeypatch.setattr(upd, "_open", fake_open)
    core.update_state.update(status="idle", msg="", available=None, progress=0)
    return core, state, tmp_path


def test_check_then_verified_download(github):
    core, state, tmp = github
    r = core.check_update()
    assert r["status"] == "available" and r["available"]["label"] == "9.0.0-beta.1" and len(state["asked"]) == 1
    f = upd.download_verified(core._releases[0], tmp / "updates", core._ua())
    assert f.name == "OilSpill727-9.0.0-beta.1.exe" and f.read_bytes() == state["exe"]


def test_wrong_checksum_or_size_installs_nothing(github):
    core, state, tmp = github
    core.check_update()
    state["sha"] = "0" * 64
    with pytest.raises(upd.UpdateError) as e:
        upd.download_verified(core._releases[0], tmp / "updates", core._ua())
    assert e.value.kind == "corrupt" and not list((tmp / "updates").iterdir())
    state["sha"], state["exe"] = hashlib.sha256(state["exe"]).hexdigest(), state["exe"] + b"more"
    with pytest.raises(upd.UpdateError):
        upd.download_verified(core._releases[0], tmp / "updates", core._ua())
    assert not list((tmp / "updates").iterdir())


def test_nothing_newer_and_release_channel(github):
    core, state, tmp = github
    core.save_settings({"update_channel": "release"})
    assert core.check_update()["status"] == "uptodate"          # the only newer one is a beta
    core.save_settings({"update_channel": "beta"})
    state["tag"] = "v0.0.2-beta.1"
    assert core.check_update()["status"] == "uptodate"
    assert core.install_update() == {"ok": False}


def test_switched_off_asks_nothing(github, monkeypatch):
    core, state, tmp = github
    core.save_settings({"update_check": False})
    monkeypatch.setattr(core, "check_update", lambda: pytest.fail("asked GitHub while switched off"))
    core.check_on_start()
    assert core.save_settings({"update_check": True})["update_check"] is True


def test_install_from_sources_is_refused(github):
    core, state, tmp = github
    core.check_update()
    assert core.install_update() == {"ok": True}
    for _ in range(50):
        if core.update_state["status"] in ("error", "restarting"):
            break
        __import__("time").sleep(0.1)
    assert core.update_state["status"] == "error" and core.update_state["msg"] == "notfrozen"   # only the built exe updates itself
