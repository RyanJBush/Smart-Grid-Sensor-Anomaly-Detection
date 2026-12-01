"""Replay the predeclared sustained-shift comparison; writes JSON to stdout."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))
from smart_grid import heldout, synthetic_series
from smart_grid.detectors import SustainedShiftDetector
from smart_grid.evaluation import evaluate_method


def compare():
    heldout.verify_shipped_freeze(ROOT)
    config = json.loads((ROOT / "config/frozen_config.json").read_text())
    protocol = json.loads((ROOT / "config/shift-v2.json").read_text())
    schedule = [event for event in synthetic_series.SCHEDULE if event[1] < 10] + protocol["heldout_schedule"]
    output = []
    for seed in protocol["seeds"]:
        readings, faults, _ = synthetic_series.build_synthetic(seed, schedule=schedule)
        detectors = heldout.build_detectors(config)
        detectors["sustained_shift"] = SustainedShiftDetector(**protocol["sustained_detector"])
        for method, detector in detectors.items():
            result = evaluate_method(readings, faults, detector, synthetic_series.partitions()["heldout"])
            aggregate = {key: result[key] for key in (
                "monitored_sensor_hours", "faults_total", "faults_missed", "false_alert_events",
                "false_alerts_per_24_sensor_hours", "mean_latency_min")}
            delays = {r["fault_id"]: r["latency_min"] for r in result["per_fault"]}
            output.append(dict(seed=seed, method=method, **aggregate, delay_minutes_by_fault=delays))
    return output


if __name__ == "__main__":
    print(json.dumps(compare(), indent=2))
