#!/usr/bin/env python3
"""Check the three OSRacer source-of-truth repositories."""

import argparse
import json
import subprocess
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]
EXPECTED_REMOTES = {
    "osrcore": "osrbot/osrcore",
    "osracer_base": "osrbot/osracer_base",
    "osracer": "osrbot/osracer",
}
EXPECTED_CAPABILITY_FIELDS = [
    "Contract",
    "Profile",
    "Schema",
    "WheelbaseMm",
    "ForwardMaxMmps",
    "ReverseMaxMmps",
    "SteeringMaxMdeg",
    "BatteryMinMv",
    "BatteryMaxMv",
]


def parse_args():
    parser = argparse.ArgumentParser(
        description="Check OSRacer source authority assumptions."
    )
    parser.add_argument("--osrcore-root", default=str(REPO_ROOT.parent / "osrcore"))
    parser.add_argument(
        "--osracer-base-root", default=str(REPO_ROOT.parent / "osracer_base")
    )
    parser.add_argument("--osracer-root", default=str(REPO_ROOT.parent / "osracer"))
    return parser.parse_args()


def run_git(repo, *args):
    return subprocess.check_output(
        ["git", "-C", str(repo), *args], text=True, stderr=subprocess.STDOUT
    ).strip()


def read_text(path):
    if not path.is_file():
        raise FileNotFoundError(path)
    return path.read_text(encoding="utf-8", errors="replace")


def check(condition, label, failures, detail=""):
    prefix = "OK" if condition else "FAIL"
    print(f"[{prefix}] {label}{': ' + detail if detail else ''}")
    if not condition:
        failures.append(label)


def check_repo(label, root, failures):
    root = Path(root).resolve()
    try:
        inside = run_git(root, "rev-parse", "--is-inside-work-tree") == "true"
    except (FileNotFoundError, subprocess.CalledProcessError):
        inside = False
    check(inside, f"{label}_repo_exists", failures, str(root))
    if not inside:
        return None
    remote = run_git(root, "remote", "get-url", "origin")
    check(EXPECTED_REMOTES[label] in remote, f"{label}_remote", failures, remote)
    branch = run_git(root, "branch", "--show-current")
    check(
        branch in ("", "main"),
        f"{label}_main_or_detached_main",
        failures,
        branch or "detached",
    )
    return root


def main():
    args = parse_args()
    failures = []
    osrcore = check_repo("osrcore", args.osrcore_root, failures)
    base = check_repo("osracer_base", args.osracer_base_root, failures)
    osracer = check_repo("osracer", args.osracer_root, failures)
    if not all((osrcore, base, osracer)):
        return 1

    protocol = read_text(osrcore / "docs/serial_protocol.md")
    serial_cmd = read_text(osrcore / "main/serial_cmd.cpp")
    capability_source = read_text(osrcore / "main/vehicle_capabilities.h")
    firmware_text = protocol + "\n" + serial_cmd
    check("v <vx_m/s> <steer_deg>" in protocol, "osrcore_v_command", failures)
    check("stream sync|legacy|off" in firmware_text, "osrcore_stream_modes", failures)
    check(
        "s px py pz vx vy vz yaw qx qy qz qw ax ay az gx gy gz" in protocol,
        "osrcore_sync_frame",
        failures,
    )
    check("sn get" in firmware_text, "osrcore_serial_number", failures)
    check("vehicle get" in firmware_text, "osrcore_vehicle_capability", failures)
    check(
        "kCapabilityContract = 1" in capability_source,
        "osrcore_capability_contract",
        failures,
    )

    driver = read_text(base / "osracer_base/chassis_driver.py")
    public_contract = json.loads(
        read_text(base / "test/fixtures/proto_1_1/firmware_contract.json")
    )
    expected_command = {
        "name": "v",
        "linear_velocity_unit": "m/s",
        "steering_angle_unit": "deg",
    }
    capability = public_contract.get("vehicle_capability", {})
    check(public_contract.get("schema_version") == 1, "base_contract_schema", failures)
    check(public_contract.get("protocol") == "1.1", "base_contract_protocol", failures)
    check(public_contract.get("command") == expected_command, "base_command_contract", failures)
    check(capability.get("request") == "vehicle get\n", "base_capability_request", failures)
    check(capability.get("contract") == 1, "base_capability_version", failures)
    check(
        capability.get("response_fields") == EXPECTED_CAPABILITY_FIELDS,
        "base_capability_fields",
        failures,
    )
    check("profiles" not in public_contract, "base_contract_has_no_profile_list", failures)
    check(
        not any((base / "config/vehicles").glob("*")),
        "base_has_no_static_vehicle_profiles",
        failures,
    )
    check(
        'f"v {speed:.3f} {math.degrees(steering):.2f}\\n"' in driver,
        "base_writes_v_command",
        failures,
    )
    check("def _version_command" in driver, "base_firmware_version_query", failures)
    check("def _profile_command" in driver, "base_profile_identity_query", failures)
    check("def _vehicle_command" in driver, "base_vehicle_capability_query", failures)
    check(
        "class VehicleCapabilities" in driver and "bind_vehicle_capabilities" in driver,
        "base_runtime_capability_binding",
        failures,
    )

    launch = read_text(osracer / "osracer_bringup/launch/chassis_ackermann.launch.py")
    readme = read_text(osracer / "README.md")
    combined = launch + "\n" + readme
    check("/dev/osrbot_base" in combined, "osracer_serial_device", failures)
    check("460800" in combined, "osracer_serial_baud", failures)
    check("config/vehicles" not in launch, "osracer_has_no_static_base_profile", failures)
    check(
        "package='osracer_base'" in launch and "executable='chassis_driver'" in launch,
        "osracer_starts_base_driver",
        failures,
    )

    if failures:
        print(f"source_authority: fail ({len(failures)} issue(s))")
        return 1
    print("source_authority: pass")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
