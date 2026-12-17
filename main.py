"""python main.py chennai"""
import json
import sys
from integrations import ApiError, ExchangeClient, WeatherClient, build_snapshot

city = sys.argv[1] if len(sys.argv) > 1 else "chennai"
try:
    print(json.dumps(build_snapshot(city, WeatherClient(), ExchangeClient()), indent=2))
except (ApiError, KeyError) as exc:
    sys.exit(f"Could not build snapshot: {exc}")
