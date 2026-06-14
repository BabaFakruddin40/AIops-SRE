import json
import sys

if len(sys.argv) < 3:
    print("Usage: python3 trigger_fault.py <service> <scenario>")
    print("Services: AuthService, PaymentService, OrderService, InventoryService, Database")
    print("Scenarios: CPU_SPIKE, MEMORY_LEAK, LATENCY_SWELL, DB_CRASH")
    sys.exit(1)

service = sys.argv[1]
scenario = sys.argv[2]

with open("fault_trigger.json", "w") as f:
    json.dump({"service": service, "scenario": scenario}, f)

print(f"Triggered {scenario} on {service}")
