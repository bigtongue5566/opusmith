from io import BytesIO
import json
import socket

import httpx
import numpy as np
import pytest
import soundfile as sf

from opusmith.assets import Openverse, RateLimited, approved, candidate_record, download, safe_url
from opusmith.model import json_write
from opusmith.project import create_project, publish


@pytest.fixture
def record():
    return {"title": "Rain", "creator": "Recorder", "source_url": "https://example.org/rain",
            "license": "cc0", "license_version": "1.0",
            "license_url": "https://creativecommons.org/publicdomain/zero/1.0/",
            "download_url": "https://example.org/audio.wav",
            "review": {"status": "verified", "checked_at": "2026-10-25T00:00:00Z",
                       "reviewer": "test", "source_license_matches": True,
                       "evidence": "Test fixture only: original source reviewed"}}


@pytest.mark.parametrize("license", ["by-nc", "by-nd", "by-nc-sa", "by-sa", "unknown"])
def test_license_restrictions(record, license):
    record["license"] = license
    assert not approved(record)


def test_search_results_never_implicitly_verified(record):
    candidate = candidate_record({"title": "Rain", "license": "cc0"})
    assert not approved(candidate)
    assert approved(record)
    record["review"]["source_license_matches"] = False
    assert not approved(record)


def test_by_requires_creator(record):
    record["license"] = "by"
    record["creator"] = ""
    assert not approved(record)


def test_contradictory_license_url_not_approved(record):
    record["license_url"] = "https://creativecommons.org/licenses/by-nc/4.0/"
    assert not approved(record)


def test_openverse_cache_and_defensive_license_filter(tmp_path):
    calls = []

    def handler(request):
        calls.append(request)
        assert request.url.params["license"] == "cc0,by"
        return httpx.Response(200, json={"results": [{"id": "one", "license": "cc0"},
                                                   {"id": "bad", "license": "by-nc"}]},
                              headers={"RateLimit-Remaining": "12"})
    with httpx.Client(transport=httpx.MockTransport(handler)) as client:
        api = Openverse(tmp_path, client=client, min_interval=0)
        a = api.search("impact")
        b = api.search("impact")
    assert a == b and len(calls) == 1
    assert [r["id"] for r in a["results"]] == ["one"]
    assert json.loads((tmp_path/"rate-limit.json").read_text())["headers"]


def test_429_long_retry_is_bounded(tmp_path):
    with httpx.Client(transport=httpx.MockTransport(lambda r: httpx.Response(
            429, headers={"Retry-After": "3600"}))) as client:
        with pytest.raises(RateLimited, match="3600"):
            Openverse(tmp_path, client=client, min_interval=0).search("impact")


@pytest.mark.parametrize("address", ["127.0.0.1", "10.0.0.1", "169.254.169.254", "::1"])
def test_ssrf_public_resolution_only(monkeypatch, address):
    monkeypatch.setattr(socket, "getaddrinfo", lambda *a, **kw:
                        [(socket.AF_INET, socket.SOCK_STREAM, 6, "", (address, 443))])
    with pytest.raises(ValueError, match="destinations"):
        safe_url("https://example.org/audio.wav")


@pytest.mark.parametrize("url", ["http://example.org/a", "https://u:p@example.org/a",
                                 "file:///secret", "https://example.org:8443/a"])
def test_bad_url_forms(url):
    with pytest.raises(ValueError):
        safe_url(url)


def test_download_validates_audio_and_redirects(record, tmp_path, monkeypatch):
    monkeypatch.setattr(socket, "getaddrinfo", lambda *a, **kw:
                        [(socket.AF_INET, socket.SOCK_STREAM, 6, "", ("8.8.8.8", 443))])
    buffer = BytesIO()
    sf.write(buffer, np.sin(np.arange(22050)*.1)*.1, 22050, format="WAV")
    requests = []

    def handler(request):
        requests.append(request)
        assert "authorization" not in request.headers
        if str(request.url).endswith("audio.wav"):
            return httpx.Response(302, headers={"location": "https://example.org/real.wav"})
        return httpx.Response(200, content=buffer.getvalue())

    with httpx.Client(transport=httpx.MockTransport(handler)) as client:
        result = download(record, tmp_path, "assets/rain.wav", client=client)
    assert len(requests) == 2 and result["audio"]["duration"] == pytest.approx(1)
    assert result["sha256"] and (tmp_path/"assets/rain.wav").exists()


def test_download_rejects_stream_size_html_and_private_redirect(record, tmp_path, monkeypatch):
    monkeypatch.setattr(socket, "getaddrinfo", lambda host, *a, **kw:
                        [(socket.AF_INET, socket.SOCK_STREAM, 6, "",
                          ("127.0.0.1" if host == "localhost" else "8.8.8.8", 443))])
    responses = [httpx.Response(200, content=b"x"*200),
                 httpx.Response(200, content=b"<html>not audio</html>"),
                 httpx.Response(302, headers={"location": "https://localhost/private"})]
    for i, response in enumerate(responses):
        with httpx.Client(transport=httpx.MockTransport(lambda r: response)) as client:
            with pytest.raises((ValueError, RuntimeError)):
                download(record, tmp_path, f"assets/fail{i}.wav", max_bytes=100, client=client)
        assert not (tmp_path/f"assets/fail{i}.wav").exists()
    assert not list((tmp_path/"assets").glob("*.part"))


def test_pending_or_hash_changed_sample_blocks_publish(score, record, tmp_path):
    from opusmith import Patch
    from opusmith.project import sha

    root = create_project(tmp_path/"song", "sample", "brief")
    sf.write(root/"assets/test.wav", np.sin(np.arange(22050)*.1)*.1, 22050)
    score.tracks[0].patch = Patch(engine="sample", sample="assets/test.wav")
    with pytest.raises(ValueError, match="provenance"):
        publish(root, score, request="sample", sample_rate=22050, mp3=False)
    record.update(file="assets/test.wav", sha256=sha(root/"assets/test.wav"), used_by_tracks=["lead"])
    json_write(root/"assets.json", [record])
    sf.write(root/"assets/test.wav", np.zeros(22050), 22050)
    with pytest.raises(ValueError, match="provenance"):
        publish(root, score, request="sample", sample_rate=22050, mp3=False)
