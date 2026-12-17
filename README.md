# T4 – External API Integration Module

Integrates two public third-party APIs (no keys needed) and processes real-time data.

| API | Data |
|---|---|
| Open-Meteo | current temperature and wind for a city |
| open.er-api.com | live USD exchange rates |

`build_snapshot()` merges both into one normalised report (°C→°F, hot/warm/cool label, FX rate).

## Reliability features
timeouts · retries with backoff on 5xx/network errors · TTL cache · custom `ApiError` · response validation

## Run
```bash
pip install -r requirements.txt
python main.py chennai       # chennai | london | "new york" | tokyo
pytest -q                    # uses httpx.MockTransport, no internet needed
```
