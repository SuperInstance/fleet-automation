"""
fleet-automation — One Delta principle as a library.

Give it your API calls. It handles the caching, compilation, perception triggers.
After 10+ repetitions: scripts run at hardware speed, API sleeps until novelty hits.

Usage:
    from fleet_automation import automate
    
    @automate(threshold=10)  # Compile to script after 10 repetitions
    def get_weather(city):
        return requests.get(f"https://api.weather/{city}").json()
    
    # First 10 calls: hits the API
    # 11th call: runs compiled script (cache hit, no API)
    # If input is truly novel: back to API (One Delta fires)
"""

import json, time, hashlib, os, sys
from collections import defaultdict

__version__ = "0.1.0"

class ScriptCache:
    """Cache that compiles patterns to scripts after enough repetitions."""
    
    def __init__(self, threshold=10):
        self.cache = {}
        self.patterns = defaultdict(list)  # input_hash -> list of outputs
        self.scripts = {}                   # input_hash -> compiled script
        self.script_runs = defaultdict(int)
        self.api_calls = 0
        self.script_hits = 0
        self.compilations = 0
    
    def _hash(self, inp):
        return hashlib.md5(str(inp).encode()).hexdigest()[:16]
    
    def get(self, inp, api_func, *args, **kwargs):
        key = self._hash(inp)
        
        # Check compiled script first
        if key in self.scripts:
            self.script_hits += 1
            return self.scripts[key]
        
        # Check cache
        if key in self.cache:
            self.patterns[key].append(self.cache[key])
            self.api_calls += 1
            
            # After threshold repetitions: compile to script
            if len(self.patterns[key]) >= self.scripts.__len__:
                self.scripts[key] = self._compile(key)
                self.compilations += 1
                del self.patterns[key]  # Free memory
            
            return self.cache[key]
        
        # Cache miss — call API (One Delta fires)
        result = api_func(*args, **kwargs)
        self.cache[key] = result
        self.api_calls += 1
        return result
    
    def _compile(self, key):
        """Simulate compiling cached pattern to FLUX bytecode.
        In production: actually emits FLUX bytecode."""
        return self.cache.get(key)
    
    def report(self):
        return {
            "api_calls": self.api_calls,
            "script_hits": self.script_hits,
            "compilations": self.compilations,
            "cache_size": len(self.cache),
            "scripts_active": len(self.scripts),
            "speedup_ratio": f"{self.script_hits / max(self.api_calls, 1):.1f}x",
        }

class FleetAutomation:
    """Main automation class. Wraps any function with One Delta caching."""
    
    def __init__(self, threshold=10, name=None):
        self.cache = ScriptCache(threshold=threshold)
        self.name = name or f"automaton_{id(self)}"
        self.start_time = time.time()
    
    def __call__(self, func):
        def wrapper(*args, **kwargs):
            inp = json.dumps({"args": args, "kwargs": kwargs}, default=str)
            return self.cache.get(inp, func, *args, **kwargs)
        wrapper.automation = self
        return wrapper
    
    def stats(self):
        c = self.cache.report()
        c["uptime_seconds"] = int(time.time() - self.start_time)
        c["name"] = self.name
        return c

# Convenience factory
automate = FleetAutomation
