#!/usr/bin/env python3
"""Create a machine-readable snapshot of the three OSRacer runtime contracts."""

import argparse
import ast
import json
import re
import subprocess
from pathlib import Path


def parse_args():
    parser = argparse.ArgumentParser(
        description="Create the OSRacer source authority snapshot."
    )
    parser.add_argument("--osrcore-root", required=True)
    parser.add_argument("--osracer-base-root", required=True)
    parser.add_argument("--osracer-root", required=True)
    parser.add_argument("--output", default="-")
    parser.add_argument("--indent", type=int, default=2)
    return parser.parse_args()


def git(repo, *args):
    return subprocess.check_output(
        ["git", "-C", str(repo), *args], text=True, stderr=subprocess.STDOUT
    ).strip()


def require_repo(path, label):
    path = Path(path).resolve()
    if git(path, "rev-parse", "--is-inside-work-tree") != "true":
        raise ValueError(f"{label} is not a Git worktree: {path}")
    return path


def read_text(path):
    return path.read_text(encoding="utf-8", errors="replace")


def find_launch_default(text, name):
    match = re.search(
        r"DeclareLaunchArgument\(\s*['\"]"
        + re.escape(name)
        + r"['\"].*?default_value\s*=\s*([^,\n)]+)",
        text,
        re.DOTALL,
    )
    if not match:
        raise ValueError(f"launch argument not found: {name}")
    return ast.literal_eval(match.group(1).strip())


def find_parameter_default(text, name):
    match = re.search(
        r"declare_parameter\(\s*['\"]"
        + re.escape(name)
        + r"['\"]\s*,\s*([^)]+)\)",
        text,
        re.DOTALL,
    )
    if not match:
        raise ValueError(f"driver parameter not found: {name}")
    return ast.literal_eval(match.group(1).strip())


def source_meta(repo):
    return {
        "ref": "main",
        "head": git(repo, "rev-parse", "HEAD"),
        "remote": git(repo, "remote", "get-url", "origin"),
        "dirty": bool(git(repo, "status", "--porcelain")),
    }


def private_source_meta(repo):
    if git(repo, "status", "--porcelain"):
        raise ValueError("osrcore-root must be a clean worktree")
    return {
        "ref": "main",
        "visibility": "private",
        "revision_published": False,
    }


def build_snapshot(osrcore, base, osracer):
    protocol = read_text(osrcore / "docs/serial_protocol.md")
    serial_cmd = read_text(osrcore / "main/serial_cmd.cpp")
    fw_update = read_text(osrcore / "main/fw_update.cpp")
    frames = read_text(osrcore / "main/serial_frames.cpp")
    capability_source = read_text(osrcore / "main/vehicle_capabilities.h")
    public_firmware_contract = json.loads(
        read_text(base / "test/fixtures/proto_1_1/firmware_contract.json")
    )
    driver = read_text(base / "osracer_base/chassis_driver.py")
    launch = read_text(osracer / "osracer_bringup/launch/chassis_ackermann.launch.py")
    readme = read_text(osracer / "README.md")

    return {
        "schema_version": 4,
        "sources": {
            "osrcore": private_source_meta(osrcore),
            "osracer_base": source_meta(base),
            "osracer": source_meta(osracer),
        },
        "osrcore_contract": {
            "velocity_command_documented": "v <vx_m/s> <steer_deg>" in protocol,
            "stream_modes_documented": "stream sync|legacy|off"
            in protocol + serial_cmd,
            "sync_frame_documented":
                "s px py pz vx vy vz yaw qx qy qz qw ax ay az gx gy gz"
                in protocol,
            "sn_get_supported": "sn get" in protocol + serial_cmd,
            "fw_version_supported": "fw version"
            in protocol + serial_cmd + fw_update,
            "vehicle_capability_supported": "vehicle get"
            in protocol + serial_cmd,
            "vehicle_capability_contract": "kCapabilityContract = 1"
            in capability_source,
            "sync_frame_sender_present": "serial_frame_send_sync" in frames,
        },
        "osracer_base_contract": {
            "public_firmware_contract": public_firmware_contract,
            "firmware_version_timeout_s": find_parameter_default(
                driver, "firmware_version_timeout"
            ),
            "writes_v_command":
                'f"v {speed:.3f} {math.degrees(steering):.2f}\\n"' in driver,
            "queries_fw_version": "def _version_command" in driver,
            "queries_profile_identity": "def _profile_command" in driver,
            "queries_vehicle_capability": "def _vehicle_command" in driver,
            "adapts_vehicle_capability_per_connection":
                "class VehicleCapabilities" in driver
                and "bind_vehicle_capabilities" in driver,
            "static_vehicle_profiles_absent": not any(
                (base / "config/vehicles").glob("*")
            ),
            "configures_stream": "def _device_mode_command" in driver,
            "requests_state": "def _state_request_command" in driver,
        },
        "osracer_contract": {
            "launch_port_name": find_launch_default(launch, "port_name"),
            "launch_baud_rate": int(find_launch_default(launch, "baud_rate")),
            "launch_cmd_watchdog_timeout_s": float(
                find_launch_default(launch, "cmd_watchdog_timeout_s")
            ),
            "launch_firmware_version_timeout_s": float(
                find_launch_default(launch, "firmware_version_timeout_s")
            ),
            "loads_static_base_profile": "config/vehicles" in launch,
            "starts_base_driver": "package='osracer_base'" in launch
            and "executable='chassis_driver'" in launch,
            "readme_documents_base_dependency": "osracer_base" in readme,
        },
    }


def main():
    args = parse_args()
    osrcore = require_repo(args.osrcore_root, "osrcore-root")
    base = require_repo(args.osracer_base_root, "osracer-base-root")
    osracer = require_repo(args.osracer_root, "osracer-root")
    text = (
        json.dumps(
            build_snapshot(osrcore, base, osracer),
            indent=args.indent,
            sort_keys=True,
        )
        + "\n"
    )
    if args.output == "-":
        print(text, end="")
    else:
        output = Path(args.output)
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(text, encoding="utf-8")
        print(f"wrote {output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
