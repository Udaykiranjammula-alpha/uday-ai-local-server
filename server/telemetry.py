"""Optional measurements from the local Android process and thermal sensor."""
from pathlib import Path
import os
import time


def read_stats(folder):
    # Rightmost parenthesis ends the process name, which may contain spaces.
    fields = (folder / "stat").read_text().rsplit(")", 1)[1].split()
    return int(fields[19]), int(fields[11]) + int(fields[12])


def sample(pid=None, sensor=None):
    metrics = {"time": time.monotonic(), "temperature_c": None,
               "peak_rss_kib": None, "identity": None, "ticks": None}
    if sensor:
        try:
            value = int(Path(sensor).read_text()) / 1000
            if -40 <= value <= 160:
                metrics["temperature_c"] = value
        except (OSError, ValueError):
            pass
    if pid:
        try:
            folder = Path("/proc") / str(int(pid))
            metrics["identity"], metrics["ticks"] = read_stats(folder)
            for line in (folder / "status").read_text().splitlines():
                if line.startswith("VmHWM:"):
                    metrics["peak_rss_kib"] = int(line.split()[1])
        except (OSError, ValueError, IndexError):
            pass
    return metrics


def summarize(before, after, frequency=None):
    cpu = None
    elapsed = after["time"] - before["time"]
    if (before["identity"] is not None and before["identity"] == after["identity"]
            and elapsed > 0 and after["ticks"] >= before["ticks"]):
        hz = frequency or os.sysconf("SC_CLK_TCK")
        cpu = round(100 * (after["ticks"] - before["ticks"]) / (elapsed * hz), 2)
    return dict(cpu_percent=cpu, process_peak_kib=after["peak_rss_kib"],
                start_c=before["temperature_c"], end_c=after["temperature_c"])
