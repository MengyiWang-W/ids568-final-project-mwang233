from __future__ import annotations

import argparse
import time
import uuid
import requests


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate simulated traffic for monitoring dashboard.")
    parser.add_argument("--base-url", default="http://127.0.0.1:8000", help="Monitoring service base URL")
    parser.add_argument("--n", type=int, default=250, help="Number of simulated requests")
    parser.add_argument("--sleep", type=float, default=0.15, help="Sleep between requests")
    args = parser.parse_args()

    endpoint = f"{args.base_url}/simulate_query"

    success = 0
    error = 0

    for i in range(1, args.n + 1):
        user_id = f"user_{uuid.uuid4().hex[:8]}"
        try:
            resp = requests.get(endpoint, params={"user_id": user_id}, timeout=10)
            resp.raise_for_status()
            payload = resp.json()

            if payload.get("status") == "success":
                success += 1
            else:
                error += 1

            if i % 25 == 0 or i == args.n:
                print(
                    f"[{i}/{args.n}] "
                    f"success={success} error={error} "
                    f"last_latency={payload.get('end_to_end_latency_sec')}"
                )

        except Exception as e:
            error += 1
            print(f"[{i}/{args.n}] request failed: {e}")

        time.sleep(args.sleep)

    print("\n=== Traffic Simulation Complete ===")
    print(f"Total requests: {args.n}")
    print(f"Success: {success}")
    print(f"Error: {error}")


if __name__ == "__main__":
    main()