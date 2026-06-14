import time
import json
import random
import os
from datetime import datetime, timezone
from fastapi import FastAPI, Body
from pydantic import BaseModel
from scenarios import SCENARIOS, get_random_scenario
import uvicorn
import threading

app = FastAPI()

SERVICES = ["AuthService", "PaymentService", "OrderService", "InventoryService", "Database"]
METRICS_FILE = os.path.join(os.path.dirname(__file__), "metrics.jsonl")
LOGS_FILE = os.path.join(os.path.dirname(__file__), "logs.jsonl")

class FixRequest(BaseModel):
    service: str

class MockSREGenerator:
    def __init__(self):
        self.active_faults = {} # service -> (scenario, start_time)

    def generate_metric(self, service, metric_name, base_val, noise_range):
        if service in self.active_faults:
            scenario_name, start_time = self.active_faults[service]
            scenario = SCENARIOS[scenario_name]
            if time.time() - start_time < scenario["duration"]:
                if scenario["metric"] == "all" or scenario["metric"] == metric_name:
                    return random.uniform(*scenario["value_range"])
            else:
                del self.active_faults[service]
        return base_val + random.uniform(-noise_range, noise_range)

    def generate_log(self, service):
        levels = ["INFO", "INFO", "INFO", "WARN", "ERROR"]
        level = random.choice(levels)
        msg = "Request processed successfully"
        if level == "WARN": msg = "Slow response from upstream"
        elif level == "ERROR": msg = "Unexpected internal error occurred"

        if service in self.active_faults:
            scenario_name, _ = self.active_faults[service]
            scenario = SCENARIOS[scenario_name]
            if random.random() < 0.7:
                level = "ERROR"
                msg = random.choice(scenario["log_keywords"])

        return {"timestamp": datetime.now(timezone.utc).isoformat(), "service": service, "level": level, "message": msg}

    def inject_fault(self, service=None, scenario=None):
        target = service if service else random.choice(SERVICES)
        scenario_name = scenario if scenario else get_random_scenario()
        self.active_faults[target] = (scenario_name, time.time())
        print(f"!!! Injecting {scenario_name} into {target} !!!")

    def clear_fault(self, service):
        if service in self.active_faults:
            print(f"*** Clearing fault from {service} ***")
            del self.active_faults[service]
            return True
        return False

    def run_loop(self):
        print(f"SRE Simulation Loop Started...")
        # Use 'a' instead of 'w' to avoid wiping data every restart if we want continuity,
        # but for demo, we clear once at start.
        open(METRICS_FILE, 'w').close()
        open(LOGS_FILE, 'w').close()

        while True:
            for service in SERVICES:
                metric_entry = {
                    "timestamp": datetime.now(timezone.utc).isoformat(),
                    "service": service,
                    "cpu_usage": self.generate_metric(service, "cpu_usage", 30, 5),
                    "mem_usage": self.generate_metric(service, "mem_usage", 40, 5),
                    "latency": self.generate_metric(service, "latency", 100, 20),
                }
                with open(METRICS_FILE, 'a') as f: f.write(json.dumps(metric_entry) + '\n')
            for _ in range(random.randint(1, 5)):
                service = random.choice(SERVICES)
                log_entry = self.generate_log(service)
                with open(LOGS_FILE, 'a') as f: f.write(json.dumps(log_entry) + '\n')
            if random.random() < 0.05: self.inject_fault()
            time.sleep(1)

generator = MockSREGenerator()

@app.post("/inject")
async def inject(request: FixRequest, scenario: str = "CPU_SPIKE"):
    generator.inject_fault(request.service, scenario)
    return {"status": "fault injected", "service": request.service, "scenario": scenario}

@app.post("/fix")
async def fix(request: FixRequest):
    success = generator.clear_fault(request.service)
    return {"status": "fixed" if success else "no fault found", "service": request.service}

@app.get("/health")
async def health():
    return {"status": "running", "active_faults": list(generator.active_faults.keys())}

@app.on_event("startup")
async def startup_event():
    thread = threading.Thread(target=generator.run_loop, daemon=True)
    thread.start()

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8001)
