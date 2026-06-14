# Fault scenarios for the AIOps simulation
import random

SCENARIOS = {
    "CPU_SPIKE": {
        "metric": "cpu_usage",
        "value_range": (85.0, 98.0),
        "log_keywords": ["CPU High", "ResourceExhausted", "ThreadBlocked"],
        "duration": 60,  # seconds
    },
    "MEMORY_LEAK": {
        "metric": "mem_usage",
        "value_range": (70.0, 95.0), # Gradually increasing
        "log_keywords": ["OutOfMemoryError", "GC Overhead limit exceeded"],
        "duration": 120,
    },
    "LATENCY_SWELL": {
        "metric": "latency",
        "value_range": (500, 2000), # milliseconds
        "log_keywords": ["ConnectionTimeout", "Slow Query", "Upstream Timeout"],
        "duration": 45,
    },
    "DB_CRASH": {
        "metric": "all",
        "value_range": (0.0, 0.0),
        "log_keywords": ["Connection Refused", "Database Unavailable", "Panic"],
        "duration": 30,
    }
}

def get_random_scenario():
    return random.choice(list(SCENARIOS.keys()))
