from __future__ import annotations

import json
import time
from pathlib import Path

import manic_benchmark_runner as runner


def main() -> None:
    env_path = Path(".agents/skills/manic-trading-benchmark-skill/.env")
    env = runner.load_env(env_path)
    client = runner.BenchmarkClient(env)
    context = {}
    submitted = []

    print(f"Using session {env.get('BENCHMARK_SESSION_ID')}")
    for _ in range(5):
        task_payload = client.next_task()
        task_data = task_payload.get("data", {})
        task_index = int(task_data["task_index"])
        print(f"Running task {task_index}: {task_data.get('title')}")

        started = time.time()
        bundle = runner.TASK_BUILDERS[task_index](task_data, client, context)
        context = bundle.context
        duration_ms = int((time.time() - started) * 1000)

        response = client.submit_task(
            task_index,
            bundle.reasoning,
            bundle.api_calls,
            bundle.external_api_calls,
            duration_ms,
        )
        submitted.append(
            {
                "task_index": task_index,
                "title": task_data.get("title"),
                "duration_ms": duration_ms,
                "submit_http": response.get("_http_status"),
            }
        )
        print(f"Submitted task {task_index} in {duration_ms}ms")

    print("Polling result...")
    result = client.poll_result()
    print(json.dumps({"submitted": submitted, "result": result}, indent=2, default=str))


if __name__ == "__main__":
    main()
