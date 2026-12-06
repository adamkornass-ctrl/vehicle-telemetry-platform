import argparse
import random
import time

import requests


def next_reading(state):
    state["speed_kmh"] = min(max(state["speed_kmh"] + random.uniform(-10, 10), 0), 130)
    state["engine_temp_c"] = min(max(state["engine_temp_c"] + random.uniform(-1, 2), 70), 110)
    return {
        "vin": state["vin"],
        "speed_kmh": round(state["speed_kmh"], 1),
        "engine_temp_c": round(state["engine_temp_c"], 1),
        "battery_v": round(random.uniform(12.2, 14.4), 2),
    }


def main():
    parser = argparse.ArgumentParser(description="Vehicle telemetry simulator")
    parser.add_argument("--url", default="http://127.0.0.1:8000")
    parser.add_argument("--vehicles", type=int, default=3)
    parser.add_argument("--interval", type=float, default=2.0)
    parser.add_argument("--bad-rate", type=float, default=0.0, help="fraction of invalid readings (0-1)")
    args = parser.parse_args()

    states = [
        {"vin": f"SIMVEH{i:011d}", "speed_kmh": 50.0, "engine_temp_c": 85.0}
        for i in range(1, args.vehicles + 1)
    ]

    print(f"Sending telemetry for {args.vehicles} vehicles to {args.url} (Ctrl+C to stop)")
    try:
        while True:
            for state in states:
                reading = next_reading(state)
                if random.random() < args.bad_rate:
                    reading["speed_kmh"] = -1
                try:
                    response = requests.post(f"{args.url}/telemetry", json=reading, timeout=5)
                    print(reading["vin"], response.status_code)
                except requests.RequestException as error:
                    print(f"{reading['vin']} connection problem: {error.__class__.__name__}")
            time.sleep(args.interval)
    except KeyboardInterrupt:
        print("Stopped")


if __name__ == "__main__":
    main()
