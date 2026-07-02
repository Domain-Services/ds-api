"""End-to-end job-manager check against real Redis + a real Dramatiq worker.

Opt-in (needs Redis on localhost:6379 and the [job-manager] extra installed):

    .venv-jm/bin/python tests/integration/test_job_manager.py

Boots the API (uvicorn) and a worker as subprocesses, POSTs an ``echo`` job,
polls until terminal, and asserts the captured logs.
"""

import os
import signal
import subprocess
import sys
import time

import httpx

PORT = 8055
BASE = f"http://127.0.0.1:{PORT}/api/v1"
ENV = {
    **os.environ,
    "REDIS_URL": "redis://localhost:6379/0",
    "JM_COMMAND_MAP": '{"echo": ["echo", "{msg}"]}',
    "PORT": str(PORT),
}
HERE = os.path.dirname(os.path.abspath(__file__))


def wait_for(check, timeout=30, interval=0.5, what="condition"):
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        result = check()
        if result:
            return result
        time.sleep(interval)
    raise TimeoutError(f"timed out waiting for {what}")


def main():
    api = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "jm_app:app", "--port", str(PORT)],
        env=ENV,
        cwd=HERE,
    )
    worker = subprocess.Popen(
        [sys.executable, "-m", "dramatiq", "tashtiot_apis_library.job_manager.tasks",
         "--processes", "1", "--threads", "1"],
        env=ENV,
    )
    try:
        def api_up():
            try:
                return httpx.get(f"{BASE}/jobs", timeout=2).status_code == 200
            except httpx.HTTPError:
                return False

        wait_for(api_up, what="API to come up")

        launch = httpx.post(
            f"{BASE}/jobs",
            json={"target": "localhost", "operation": "echo",
                  "params": {"msg": "hello from ds-api"}},
        )
        assert launch.status_code == 202, launch.text
        job_id = launch.json()["job_id"]
        print(f"launched {job_id}")

        def terminal():
            record = httpx.get(f"{BASE}/jobs/{job_id}").json()
            return record if record["status"] in ("succeeded", "failed", "cancelled") else None

        record = wait_for(terminal, what="job to finish")
        assert record["status"] == "succeeded", record
        logs = httpx.get(f"{BASE}/jobs/{job_id}/logs").text
        assert logs == "hello from ds-api", repr(logs)

        # unknown operation is rejected at launch
        bad = httpx.post(f"{BASE}/jobs", json={"target": "x", "operation": "nope"})
        assert bad.status_code == 422, bad.text

        print("INTEGRATION OK: job queued, executed by worker, logs match")
    finally:
        for proc in (api, worker):
            proc.send_signal(signal.SIGINT)
        for proc in (api, worker):
            proc.wait(timeout=15)


if __name__ == "__main__":
    main()
