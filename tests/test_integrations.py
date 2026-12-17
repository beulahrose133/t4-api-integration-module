import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
import httpx, pytest
from integrations import ApiClient, ApiError, ExchangeClient, WeatherClient, build_snapshot


def make(handler):
    return ApiClient("https://x.test", retries=3, backoff=0, transport=httpx.MockTransport(handler))


def handler(request):
    if "open-meteo" in str(request.url) or "forecast" in request.url.path:
        return httpx.Response(200, json={"current_weather": {"temperature": 31.0, "windspeed": 9.5, "time": "2026-12-07T10:00"}})
    return httpx.Response(200, json={"rates": {"INR": 84.5}})


def test_snapshot_processing():
    snap = build_snapshot("chennai", WeatherClient(make(handler)), ExchangeClient(make(handler)))
    assert snap["temperature_f"] == 87.8 and snap["feels"] == "hot" and snap["fx_rate"] == 84.5


def test_retry_then_success():
    calls = {"n": 0}

    def flaky(request):
        calls["n"] += 1
        return httpx.Response(503) if calls["n"] < 3 else httpx.Response(200, json={"ok": True})

    assert make(flaky).get_json("/a") == {"ok": True} and calls["n"] == 3


def test_fails_after_retries():
    with pytest.raises(ApiError):
        make(lambda r: httpx.Response(500)).get_json("/a")


def test_cache_avoids_second_call():
    calls = {"n": 0}

    def h(request):
        calls["n"] += 1
        return httpx.Response(200, json={"v": 1})

    c = make(h)
    c.get_json("/a"); c.get_json("/a")
    assert calls["n"] == 1


def test_bad_payload_and_unknown_currency():
    with pytest.raises(ApiError):
        WeatherClient(make(lambda r: httpx.Response(200, json={}))).current(1, 1)
    with pytest.raises(ApiError):
        ExchangeClient(make(lambda r: httpx.Response(200, json={"rates": {}}))).rate("USD", "XYZ")
