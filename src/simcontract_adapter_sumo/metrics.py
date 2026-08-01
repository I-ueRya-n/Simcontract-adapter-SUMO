"""Normalized metric extraction for the minimal SUMO scenario."""
from __future__ import annotations

from pathlib import Path
import xml.etree.ElementTree as ET
from typing import Any


def parse_tripinfo_metrics(path: Path) -> dict[str, Any]:
    """Extract small normalized metrics from SUMO tripinfo output."""
    root = ET.parse(path).getroot()
    tripinfos = list(root.findall("tripinfo"))
    vehicle_ids = sorted(item.attrib["id"] for item in tripinfos)
    durations = [float(item.attrib.get("duration", "0")) for item in tripinfos]
    route_lengths = [float(item.attrib.get("routeLength", "0")) for item in tripinfos]
    total_duration = sum(durations)
    total_route_length = sum(route_lengths)
    return {
        "vehicle_count": len(tripinfos),
        "vehicle_ids": vehicle_ids,
        "total_duration_seconds": total_duration,
        "mean_duration_seconds": total_duration / len(durations) if durations else 0.0,
        "total_route_length_meters": total_route_length,
        "mean_route_length_meters": total_route_length / len(route_lengths) if route_lengths else 0.0,
    }
