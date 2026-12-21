import os
import time

import psutil

SLEEP_SECONDS = float(os.environ.get("LAB6_BOT_SLEEP", "60"))

for sample in range(1, 4):
    cpu = psutil.cpu_percent(interval=1)
    ram = psutil.virtual_memory().percent
    print(f"Local | Sample {sample} | CPU: {cpu:.1f}% | RAM: {ram:.1f}%")
    if sample < 3:
        time.sleep(SLEEP_SECONDS)
