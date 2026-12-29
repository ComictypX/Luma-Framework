"""Summarize Luma UE TAA detection in one local ReShade log."""

import argparse
import json
import re
from pathlib import Path


# See Source/Games/Unreal Engine/main.cpp. A candidate is only a shader
# match. The later message follows validation of the bound resources.
TAA = re.compile(
    r"UE4: Detected UE4 TAA(?P<candidate> shader Candidate)?\. "
    r"Hash: 0x(?P<hash>[0-9A-Fa-f]{8})\b"
)
ENGINE = re.compile(r"UE: Engine (\d+\.\d+\.\d+)\b")


def summarize(lines):
    """Only return allowlisted metadata, never raw log messages."""
    candidates, detected, engines = set(), set(), set()
    for line in lines:
        engine = ENGINE.search(line)
        if engine:
            engines.add(engine.group(1))
        match = TAA.search(line)
        if match:
            target = candidates if match["candidate"] else detected
            target.add("0x" + match["hash"].upper())

    status = "no_detection_marker"
    if detected:
        status = "taa_detected"
    elif candidates:
        status = "candidate_only"
    return {
        "status": status,
        "reported_engine_versions": sorted(engines),
        "candidate_hashes": sorted(candidates),
        "detected_hashes": sorted(detected),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("log", type=Path, help="ReShade.log from one game session")
    args = parser.parse_args()
    try:
        with args.log.open(encoding="utf-8-sig", errors="replace") as log:
            result = summarize(log)
    except OSError as exc:
        parser.error(f"Cannot read the supplied log ({exc.strerror}).")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
