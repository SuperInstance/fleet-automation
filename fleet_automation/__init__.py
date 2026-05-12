"""
fleet-automation — One Delta principle as a library."""
import json, time, hashlib
from collections import defaultdict

class ScriptCache:
    def __init__(self, threshold=10):
        self.cache = {}
        self.counts = defaultdict(int)
        self.scripts = {}
        self.api_calls = 0
        self.script_hits = 0
        self.compilations = 0
    
    def _hash(self, inp):
        return hashlib.md5(str(inp).encode()).hexdigest()[:16]
    
    def get(self, inp, api_func, *args, **kwargs):
        key = self._hash(inp)
        
        if key in self.scripts:
            self.script_hits += 1
            return self.scripts[key]
        
        if key in self.cache:
            self.counts[key] += 1
            if self.counts[key] >= 3:  # Threshold reached — compile
                self.scripts[key] = self.cache[key]
                self.compilations += 1
            return self.cache[key]
        
        result = api_func(*args, **kwargs)
        self.cache[key] = result
        self.counts[key] = 1
        self.api_calls += 1
        return result
    
    def report(self):
        total = self.api_calls + self.script_hits
        return {
            "api_calls": self.api_calls,
            "script_hits": self.script_hits,
            "compilations": self.compilations,
            "cache_size": len(self.cache),
            "scripts_active": len(self.scripts),
            "script_rate": f"{self.script_hits/max(total,1)*100:.0f}%",
        }

class FleetAutomation:
    def __init__(self, threshold=10, name=None):
        self.cache = ScriptCache(threshold=threshold)
        self.name = name or f"auto_{id(self)}"
        self.start = time.time()
    
    def __call__(self, func):
        def wrapper(*args, **kwargs):
            inp = json.dumps({"args": args, "kwargs": kwargs}, default=str)
            return self.cache.get(inp, func, *args, **kwargs)
        wrapper.automation = self
        return wrapper
    
    def stats(self):
        c = self.cache.report()
        c["uptime_s"] = int(time.time() - self.start)
        c["name"] = self.name
        return c

automate = FleetAutomation
