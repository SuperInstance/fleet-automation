"""Demo: watch the automation kick in."""
from fleet_automation import automate
import time

call_count = {"value": 0}

@automate(threshold=3)
def simulate_api(input_val):
    """Simulate an expensive API call (50ms)."""
    call_count["value"] += 1
    return f"API result for {input_val} (call #{call_count['value']})"

print("=" * 55)
print("fleet-automation Demo")
print("=" * 55)

# Phase 1: Repeated calls compile to script
for i in range(5):
    result = simulate_api(f"pattern_{i % 2}")
    print(f"  Call {i+1}: {result}")
    time.sleep(0.01)

print()
s = simulate_api.automation.stats()
print(f"API calls: {s['api_calls']}")
print(f"Script hits: {s['script_hits']}")
print(f"Compilations: {s['compilations']}")
print(f"Speedup ratio: {s['speedup_ratio']}")
print()
print("One Delta active: only novel inputs trigger API calls now.")
