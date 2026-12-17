"""Concrete integrations: Open-Meteo (weather) and open.er-api.com (exchange rates). No API keys needed."""
from datetime import datetime, timezone
from .client import ApiClient, ApiError

CITIES = {"chennai": (13.08, 80.27), "london": (51.51, -0.13), "new york": (40.71, -74.01), "tokyo": (35.68, 139.69)}


class WeatherClient:
    def __init__(self, client: ApiClient | None = None):
        self.api = client or ApiClient("https://api.open-meteo.com")

    def current(self, lat: float, lon: float) -> dict:
        data = self.api.get_json("/v1/forecast", {"latitude": lat, "longitude": lon, "current_weather": "true"})
        cw = data.get("current_weather")
        if not cw:
            raise ApiError("weather response missing 'current_weather'")
        return {"temperature_c": cw["temperature"], "windspeed_kmh": cw["windspeed"], "time": cw["time"]}


class ExchangeClient:
    def __init__(self, client: ApiClient | None = None):
        self.api = client or ApiClient("https://open.er-api.com")

    def rate(self, base: str = "USD", target: str = "INR") -> float:
        data = self.api.get_json(f"/v6/latest/{base.upper()}")
        rates = data.get("rates", {})
        if target.upper() not in rates:
            raise ApiError(f"unknown currency {target}")
        return float(rates[target.upper()])


def build_snapshot(city: str, weather: WeatherClient, fx: ExchangeClient, base="USD", target="INR") -> dict:
    """Process real-time third-party data into one normalised report."""
    lat, lon = CITIES[city.lower()]
    w = weather.current(lat, lon)
    return {
        "city": city.title(),
        "temperature_c": w["temperature_c"],
        "temperature_f": round(w["temperature_c"] * 9 / 5 + 32, 1),
        "feels": "hot" if w["temperature_c"] >= 30 else "warm" if w["temperature_c"] >= 20 else "cool",
        "windspeed_kmh": w["windspeed_kmh"],
        "fx_pair": f"{base}/{target}",
        "fx_rate": round(fx.rate(base, target), 4),
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    }
