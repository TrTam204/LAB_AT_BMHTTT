import logging
import os
import time
from pathlib import Path

import psutil

LOG_FILE = Path(__file__).resolve().parent / "system_monitor.log"
SLEEP_SECONDS = float(os.environ.get("LAB6_MONITOR_SLEEP", "10"))

logging.basicConfig(
    filename=str(LOG_FILE),
    filemode="w",
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
)


def log_sample(sample_index: int) -> None:
    cpu = psutil.cpu_percent(interval=1)
    mem = psutil.virtual_memory().percent
    disk = psutil.disk_usage(Path.cwd().anchor).percent
    net = psutil.net_io_counters()

    logging.info(
        "Sample %d | CPU: %.1f%% | Memory: %.1f%% | Disk: %.1f%% | Net sent: %d | Net recv: %d",
        sample_index,
        cpu,
        mem,
        disk,
        net.bytes_sent,
        net.bytes_recv,
    )

    procs = []
    for proc in psutil.process_iter(["pid", "name"]):
        try:
            procs.append((proc.info["pid"], proc.info["name"] or "unknown"))
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue
        if len(procs) >= 5:
            break

    for pid, name in procs:
        logging.info("Sample %d | Process PID=%s | Name=%s", sample_index, pid, name)


def main() -> None:
    for i in range(1, 4):
        log_sample(i)
        if i < 3:
            time.sleep(SLEEP_SECONDS)
    print(f"Saved: {LOG_FILE.name}")


if __name__ == "__main__":
    main()
