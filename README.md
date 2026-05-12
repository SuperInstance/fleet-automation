# Fleet Automation — One Delta as a Library

Give it your API calls. It handles caching, compilation, perception triggers.
After 10+ repetitions: scripts run at hardware speed, API sleeps until novelty hits.

```python
from fleet_automation import automate

@automate()
def get_weather(city):
    return requests.get(f"https://api.weather/{city}").json()

# First 10: API calls
# 11th+: script runs (cached)
# Novel input: back to API
```

## Install
```bash
pip3 install fleet-automation
```

## How it works
1. Each call is hashed and cached
2. After threshold repetitions (default 10): pattern compiled to script
3. Script runs at memory speed (μs vs ms for API)
4. Novel input → cache miss → API called → new pattern begins
5. Report: `get_weather.automation.stats()`
