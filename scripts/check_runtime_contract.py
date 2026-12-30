#!/usr/bin/env python3
"""Check that osracer_lab hardware parameters match the upper-computer repo."""

import argparse
import ast
import json
import os
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
ASSETS_SRC = REPO_ROOT / "source" / "osracer_lab_assets"
if str(ASSETS_SRC) not in sys.path:
    sys.path.insert(0, str(ASSETS_SRC))

from hardware_params_loader import hardware_summary


def parse_args():
    parser = argparse.ArgumentParser(description="Check OSRacer runtime contract drift.")
    parser.add_argument(
        "--osracer-root",
        default=os.environ.get("OSRACER_ROOT", str(REPO_ROOT.parent / "osracer")),
        help="Path to the upper-computer osracer repo",
    )
    parser.add_argument(
        "--osracer-base-root",
        default=os.environ.get(
            "OSRACER_BASE_ROOT",
            str(REPO_ROOT.parent / "osracer_base"),
        ),
        help="Path to the public osracer_base repo",
    )
    parser.add_argument("--strict-extrinsics", action="store_true", help="Fail on URDF vs static TF disagreement")
    return parser.parse_args()


def read_text(path):
    if not path.is_file():
        raise FileNotFoundError(path)
    return path.read_text(errors="replace")


REQUIRED_OSRACER_FILES = (
    "osracer_bringup/launch/chassis_ackermann.launch.py",
    "osracer_bringup/launch/usb_cam.launch.py",
    "osracer_description/launch/robot_description_tf.launch.py",
    "osracer_description/urdf/osracer.urdf",
    "osracer_race/config/vehicle.yaml",
    "osracer_sim/launch/base_sim.launch.py",
)

REQUIRED_BASE_FILES = (
    "osracer_base/chassis_driver.py",
    "test/fixtures/proto_1_1/firmware_contract.json",
)

REQUIRED_LOCAL_FILES = (
    "scripts/jetson/jetson_environment_report.py",
    "scripts/jetson/jetson_measurement_session.sh",
    "scripts/jetson/jetson_performance_profile.sh",
    "scripts/jetson/jetson_sensor_preflight.sh",
    "scripts/jetson/jetson_sensor_summary.py",
    "scripts/jetson/serial_latency_probe.py",
    "scripts/policy/benchmark_policy_inference.py",
    "scripts/policy/build_tensorrt_engine.sh",
    "scripts/policy/policy_replay_csv.py",
    "scripts/policy/policy_replay_summary.py",
    "scripts/policy/verify_jetson_deployment.py",
    "scripts/create_measurement_pack.py",
    "scripts/run_sim2real_replay_pipeline.py",
    "ros/osracer_lab_runtime/package.xml",
    "ros/osracer_lab_runtime/launch/policy_inference.launch.py",
    "source/osracer_lab_assets/data/Robots/OSRacer/osracer.urdf",
    "source/osracer_lab_tasks/osracer_lab_tasks/common/actions.py",
)


def validate_roots(osracer_root, osracer_base_root):
    missing = [
        *(f"osracer:{path}" for path in REQUIRED_OSRACER_FILES if not (osracer_root / path).is_file()),
        *(f"osracer_base:{path}" for path in REQUIRED_BASE_FILES if not (osracer_base_root / path).is_file()),
        *(f"osracer_lab:{path}" for path in REQUIRED_LOCAL_FILES if not (REPO_ROOT / path).is_file()),
    ]
    if not missing:
        return True
    print("[BLOCKED] runtime contract check cannot run")
    print(f"  osracer_root: {osracer_root}")
    print(f"  osracer_base_root: {osracer_base_root}")
    print("  missing required file(s):")
    for path in missing:
        print(f"    - {path}")
    print("  Set OSRACER_ROOT and OSRACER_BASE_ROOT to clean main checkouts, for example:")
    print("    OSRACER_ROOT=/path/to/osracer OSRACER_BASE_ROOT=/path/to/osracer_base \\")
    print("      scripts/validate_osracer_lab.sh runtime-contract")
    return False


def find_default_launch_value(text, argument_name):
    pattern = re.compile(
        r"DeclareLaunchArgument\(\s*['\"]"
        + re.escape(argument_name)
        + r"['\"].*?default_value\s*=\s*([^,\n)]+)",
        re.DOTALL,
    )
    match = pattern.search(text)
    if not match:
        raise ValueError(f"Launch argument not found: {argument_name}")
    expr = match.group(1).strip()
    if expr.startswith("TextSubstitution"):
        inner = re.search(r"text\s*=\s*(['\"].*?['\"])", expr)
        if inner:
            return ast.literal_eval(inner.group(1))
    return ast.literal_eval(expr)


def find_declared_parameter_default(text, parameter_name):
    pattern = re.compile(
        r"declare_parameter\(\s*['\"]"
        + re.escape(parameter_name)
        + r"['\"]\s*,\s*([^)]+)\)",
        re.DOTALL,
    )
    match = pattern.search(text)
    if not match:
        raise ValueError(f"Declared parameter not found: {parameter_name}")
    return ast.literal_eval(match.group(1).strip())


def find_profile_value(text, parameter_name):
    pattern = re.compile(
        r"^\s*" + re.escape(parameter_name) + r"\s*:\s*([^#\n]+)",
        re.MULTILINE,
    )
    match = pattern.search(text)
    if not match:
        raise ValueError(f"Upper-model parameter not found: {parameter_name}")
    value = match.group(1).strip()
    try:
        return ast.literal_eval(value)
    except (SyntaxError, ValueError):
        return value


def find_camera_param(text, key):
    pattern = re.compile(r"['\"]" + re.escape(key) + r"['\"]\s*:\s*([^,\n}]+)")
    match = pattern.search(text)
    if not match:
        raise ValueError(f"Camera parameter not found: {key}")
    return ast.literal_eval(match.group(1).strip())


def parse_urdf_extrinsics(urdf_path):
    root = ET.parse(urdf_path).getroot()
    result = {}
    for joint in root.findall("joint"):
        parent = joint.find("parent")
        child = joint.find("child")
        origin = joint.find("origin")
        if parent is None or child is None or origin is None:
            continue
        if parent.attrib.get("link") != "base_link":
            continue
        child_name = child.attrib.get("link")
        if child_name not in {"camera_link", "laser", "imu_link"}:
            continue
        xyz = tuple(float(v) for v in origin.attrib.get("xyz", "0 0 0").split())
        rpy = tuple(float(v) for v in origin.attrib.get("rpy", "0 0 0").split())
        result[child_name] = xyz + rpy
    return result


def parse_static_tf_extrinsics(text):
    frames = {}
    current = None
    values = {}
    for line in text.splitlines():
        child_match = re.search(r'"--child-frame-id",\s*"([^"]+)"', line)
        if child_match:
            current = child_match.group(1)
            frames[current] = values
            values = {}
        key_match = re.search(r'"--(x|y|z|roll|pitch|yaw)",\s*"([^"]+)"', line)
        if key_match:
            values[key_match.group(1)] = float(key_match.group(2))
    return {
        name: (
            value.get("x", 0.0),
            value.get("y", 0.0),
            value.get("z", 0.0),
            value.get("roll", 0.0),
            value.get("pitch", 0.0),
            value.get("yaw", 0.0),
        )
        for name, value in frames.items()
        if name in {"camera_link", "laser", "imu_link", "base_link"}
    }


def parse_wheel_geometry(urdf_path):
    root = ET.parse(urdf_path).getroot()
    joints = {}
    for joint in root.findall("joint"):
        origin = joint.find("origin")
        if origin is None:
            continue
        joints[joint.attrib["name"]] = tuple(
            float(value) for value in origin.attrib.get("xyz", "0 0 0").split()
        )

    front_left_y = joints["left_steering_hinge_joint"][1] + joints["Left_front_wheel_joint"][1]
    front_right_y = joints["right_steering_hinge_joint"][1] + joints["right_front_wheel_joint"][1]
    front_left_x = joints["left_steering_hinge_joint"][0] + joints["Left_front_wheel_joint"][0]
    front_right_x = joints["right_steering_hinge_joint"][0] + joints["right_front_wheel_joint"][0]
    rear_left_y = joints["left_rear_wheel_joint"][1]
    rear_right_y = joints["right_rear_wheel_joint"][1]
    rear_left_x = joints["left_rear_wheel_joint"][0]
    rear_right_x = joints["right_rear_wheel_joint"][0]

    wheel_links = {
        "Left_front_wheel_link",
        "right_front_wheel_link",
        "left_rear_wheel_link",
        "right_rear_wheel_link",
    }
    scales = []
    for link in root.findall("link"):
        if link.attrib.get("name") not in wheel_links:
            continue
        for kind in ("visual", "collision"):
            mesh = link.find(f"{kind}/geometry/mesh")
            if mesh is None:
                raise ValueError(f"missing {kind} wheel mesh: {link.attrib.get('name')}")
            scales.append(tuple(float(value) for value in mesh.attrib.get("scale", "1 1 1").split()))
    return {
        "wheelbase_m": (
            (front_left_x + front_right_x) - (rear_left_x + rear_right_x)
        ) / 2.0,
        "front_track_m": front_left_y - front_right_y,
        "rear_track_m": rear_left_y - rear_right_y,
        "mesh_scales": scales,
    }


def check_lab_drive_axes(urdf_path, failures):
    # RCCarRWDAction sends the same positive rate to both wheels for forward travel.
    # In the Lab model both rear joint frames are aligned with base_link (X forward, Z up).
    root = ET.parse(urdf_path).getroot()
    for side in ("left", "right"):
        name = f"{side}_rear_wheel_joint"
        joint = root.find(f"joint[@name='{name}']")
        if joint is None or joint.find("parent") is None or joint.find("axis") is None:
            raise ValueError(f"missing drive joint, parent or axis: {name}")
        origin = joint.find("origin")
        rpy = origin.get("rpy", "0 0 0") if origin is not None else "0 0 0"
        check_equal(f"lab_{name}_parent", joint.find("parent").get("link"), "base_link", failures)
        check_equal(f"lab_{name}_rpy", tuple(map(float, rpy.split())), (0.0, 0.0, 0.0), failures)
        axis = tuple(map(float, joint.find("axis").get("xyz", "").split()))
        check_equal(f"lab_{name}_axis", axis, (0.0, 1.0, 0.0), failures)


def nearly_equal_tuple(left, right, tol=1e-9):
    return len(left) == len(right) and all(abs(a - b) <= tol for a, b in zip(left, right))


def check_equal(name, actual, expected, failures):
    if actual == expected:
        print(f"[OK] {name}: {actual}")
    else:
        print(f"[FAIL] {name}: actual={actual!r} expected={expected!r}")
        failures.append(name)


def check_float(name, actual, expected, failures, tol=1e-9):
    if abs(float(actual) - float(expected)) <= tol:
        print(f"[OK] {name}: {actual}")
    else:
        print(f"[FAIL] {name}: actual={actual!r} expected={expected!r}")
        failures.append(name)


def main():
    args = parse_args()
    osracer_root = Path(args.osracer_root).resolve()
    osracer_base_root = Path(args.osracer_base_root).resolve()
    if not validate_roots(osracer_root, osracer_base_root):
        return 2
    params = hardware_summary()
    runtime = params["real_runtime"]
    chassis = params["chassis"]
    camera = params["camera_ar0234"]["ros_runtime"]
    extrinsics = params["sensor_extrinsics"]
    failures = []
    warnings = []

    chassis_launch = read_text(osracer_root / "osracer_bringup/launch/chassis_ackermann.launch.py")
    chassis_bridge = read_text(osracer_base_root / "osracer_base/chassis_driver.py")
    base_contract = json.loads(
        read_text(
            osracer_base_root
            / "test/fixtures/proto_1_1/firmware_contract.json"
        )
    )
    camera_launch = read_text(osracer_root / "osracer_bringup/launch/usb_cam.launch.py")
    race_vehicle = read_text(osracer_root / "osracer_race/config/vehicle.yaml")
    sim_launch = read_text(osracer_root / "osracer_sim/launch/base_sim.launch.py")
    static_tf_launch = read_text(osracer_root / "osracer_description/launch/robot_description_tf.launch.py")
    sensor_preflight_tool = read_text(REPO_ROOT / "scripts/jetson/jetson_sensor_preflight.sh")
    measurement_session_tool = read_text(REPO_ROOT / "scripts/jetson/jetson_measurement_session.sh")
    urdf_path = osracer_root / "osracer_description/urdf/osracer.urdf"
    lab_urdf_path = REPO_ROOT / "source/osracer_lab_assets/data/Robots/OSRacer/osracer.urdf"
    lab_actions = read_text(REPO_ROOT / "source/osracer_lab_tasks/osracer_lab_tasks/common/actions.py")
    replay_pipeline = read_text(REPO_ROOT / "scripts/run_sim2real_replay_pipeline.py")
    measurement_pack = read_text(REPO_ROOT / "scripts/create_measurement_pack.py")

    check_float("confirmed_wheelbase_m", chassis["wheelbase_m"], 0.285, failures)
    check_float("confirmed_track_width_m", chassis["track_width_m"], 0.215, failures)
    check_float("confirmed_wheel_radius_m", chassis["wheel_radius_m"], 0.0425, failures)
    check_equal("serial_port", find_default_launch_value(chassis_launch, "port_name"), runtime["serial_port"], failures)
    check_equal("serial_baud", int(find_default_launch_value(chassis_launch, "baud_rate")), runtime["serial_baud"], failures)
    check_equal(
        "osracer_has_no_static_base_profile",
        "config/vehicles" not in chassis_launch,
        True,
        failures,
    )
    check_equal(
        "base_has_no_static_vehicle_profiles",
        not any((osracer_base_root / "config/vehicles").glob("*")),
        True,
        failures,
    )
    check_float(
        "race_wheelbase",
        find_profile_value(race_vehicle, "wheelbase"),
        chassis["wheelbase_m"],
        failures,
    )
    check_float("race_track_width", find_profile_value(race_vehicle, "track_width"), chassis["track_width_m"], failures)
    check_float("race_wheel_radius", find_profile_value(race_vehicle, "wheel_radius"), chassis["wheel_radius_m"], failures)
    check_float("sim_track_width", find_default_launch_value(sim_launch, "track_width"), chassis["track_width_m"], failures)
    check_float("sim_wheel_radius", find_default_launch_value(sim_launch, "wheel_radius"), chassis["wheel_radius_m"], failures)
    race_max_steering = float(
        find_profile_value(race_vehicle, "max_steering_angle")
    )
    check_float("race_max_steering_rad", race_max_steering, 0.5235987756, failures)
    check_equal(
        "policy_steering_within_upper_model_limit",
        chassis["simulation_max_steering_rad"] <= race_max_steering,
        True,
        failures,
    )
    capability = base_contract.get("vehicle_capability", {})
    check_equal("base_contract_schema", base_contract.get("schema_version"), 1, failures)
    check_equal("base_contract_protocol", base_contract.get("protocol"), "1.1", failures)
    check_equal(
        "base_capability_request", capability.get("request"), "vehicle get\n", failures
    )
    check_equal("base_capability_version", capability.get("contract"), 1, failures)
    check_equal(
        "base_capability_fields",
        capability.get("response_fields"),
        [
            "Contract",
            "Profile",
            "Schema",
            "WheelbaseMm",
            "ForwardMaxMmps",
            "ReverseMaxMmps",
            "SteeringMaxMdeg",
            "BatteryMinMv",
            "BatteryMaxMv",
        ],
        failures,
    )
    check_float(
        "cmd_watchdog_timeout_s",
        find_default_launch_value(chassis_launch, "cmd_watchdog_timeout_s"),
        runtime["command_watchdog_timeout_s"],
        failures,
    )
    check_float(
        "firmware_version_timeout_s",
        find_declared_parameter_default(chassis_bridge, "firmware_version_timeout"),
        runtime["firmware_version_timeout_s"],
        failures,
    )
    check_equal("queries_fw_version_on_startup", "def _version_command" in chassis_bridge, True, failures)
    check_equal("logs_projectver_on_startup", "Chassis firmware ProjectVer:" in chassis_bridge, True, failures)
    check_equal("forces_stream_sync_on_startup", "def _device_mode_command" in chassis_bridge, True, failures)
    check_equal("requests_initial_sync_frame", "def _state_request_command" in chassis_bridge, True, failures)
    check_equal("checks_profile_identity", "profile get\\n" in chassis_bridge, True, failures)
    check_equal("queries_vehicle_capability", "def _vehicle_command" in chassis_bridge, True, failures)
    check_equal(
        "binds_vehicle_capability_per_connection",
        "class VehicleCapabilities" in chassis_bridge
        and "bind_vehicle_capabilities" in chassis_bridge,
        True,
        failures,
    )
    for parameter in ("wheelbase_m", "track_width_m", "wheel_radius_m"):
        check_equal(
            f"lab_action_uses_shared_{parameter}",
            f'OSRACER_CHASSIS["{parameter}"]' in lab_actions,
            True,
            failures,
        )
    osracer_geometry = parse_wheel_geometry(urdf_path)
    check_lab_drive_axes(lab_urdf_path, failures)
    lab_geometry = parse_wheel_geometry(lab_urdf_path)
    expected_mesh_scale = (
        chassis["wheel_collision_radial_scale"],
        1.0,
        chassis["wheel_collision_radial_scale"],
    )
    check_float("osracer_urdf_wheelbase", osracer_geometry["wheelbase_m"], chassis["wheelbase_m"], failures)
    check_float(
        "osracer_urdf_front_track_width",
        osracer_geometry["front_track_m"],
        chassis["track_width_m"],
        failures,
        tol=1e-5,
    )
    check_float(
        "osracer_urdf_rear_track_width",
        osracer_geometry["rear_track_m"],
        chassis["track_width_m"],
        failures,
        tol=1e-5,
    )
    check_equal(
        "osracer_urdf_wheel_visual_and_collision_scales",
        all(nearly_equal_tuple(scale, expected_mesh_scale) for scale in osracer_geometry["mesh_scales"])
        and len(osracer_geometry["mesh_scales"]) == 8,
        True,
        failures,
    )
    check_float("lab_wheelbase", lab_geometry["wheelbase_m"], chassis["wheelbase_m"], failures)
    check_float("lab_front_track_width", lab_geometry["front_track_m"], chassis["track_width_m"], failures, tol=1e-5)
    check_float("lab_rear_track_width", lab_geometry["rear_track_m"], chassis["track_width_m"], failures, tol=1e-5)
    check_equal(
        "lab_wheel_visual_and_collision_scales",
        all(nearly_equal_tuple(scale, expected_mesh_scale) for scale in lab_geometry["mesh_scales"])
        and len(lab_geometry["mesh_scales"]) == 8,
        True,
        failures,
    )
    check_equal(
        "portable_sim2real_paths",
        all(value not in replay_pipeline + measurement_pack for value in ("/home/", "/Users/")),
        True,
        failures,
    )
    check_equal("replay_uses_home_relative_isaaclab", "Path.home()" in replay_pipeline, True, failures)
    check_equal("measurement_pack_uses_root_override", "OSRACER_LAB_ROOT" in measurement_pack, True, failures)
    check_equal("camera_device", find_camera_param(camera_launch, "video_device"), camera["device"], failures)
    check_equal(
        "camera_resolution",
        (find_camera_param(camera_launch, "image_width"), find_camera_param(camera_launch, "image_height")),
        camera["configured_resolution_px"],
        failures,
    )
    check_float("camera_fps", find_camera_param(camera_launch, "framerate"), camera["configured_fps"], failures)
    check_equal("camera_pixel_format", find_camera_param(camera_launch, "pixel_format"), camera["pixel_format"], failures)
    ros_default = f'ROS_DISTRO_NAME="${{ROS_DISTRO:-{runtime["ros_distro"]}}}"'
    for name, text in (
        ("jetson_sensor_preflight_ros_distro", sensor_preflight_tool),
        ("jetson_measurement_session_ros_distro", measurement_session_tool),
    ):
        check_equal(name, ros_default in text, True, failures)

    urdf = parse_urdf_extrinsics(urdf_path)
    static_tf = parse_static_tf_extrinsics(static_tf_launch)
    expected_pairs = {
        "camera_link": (
            extrinsics["urdf_base_link_to_camera_link_xyz_rpy"],
            extrinsics["static_tf_base_link_to_camera_link_xyz_rpy"],
        ),
        "laser": (
            extrinsics["urdf_base_link_to_laser_xyz_rpy"],
            extrinsics["static_tf_base_link_to_laser_xyz_rpy"],
        ),
        "imu_link": (
            extrinsics["urdf_base_link_to_imu_link_xyz_rpy"],
            extrinsics["static_tf_base_link_to_imu_link_xyz_rpy"],
        ),
    }
    for frame, (expected_urdf, expected_static) in expected_pairs.items():
        if not nearly_equal_tuple(urdf.get(frame, ()), expected_urdf):
            failures.append(f"urdf_extrinsic_{frame}")
            print(f"[FAIL] urdf_extrinsic_{frame}: actual={urdf.get(frame)!r} expected={expected_urdf!r}")
        else:
            print(f"[OK] urdf_extrinsic_{frame}: {expected_urdf}")
        if not nearly_equal_tuple(static_tf.get(frame, ()), expected_static):
            failures.append(f"static_tf_extrinsic_{frame}")
            print(f"[FAIL] static_tf_extrinsic_{frame}: actual={static_tf.get(frame)!r} expected={expected_static!r}")
        else:
            print(f"[OK] static_tf_extrinsic_{frame}: {expected_static}")
        if not nearly_equal_tuple(expected_urdf, expected_static):
            warnings.append(f"{frame}: URDF and static TF differ")

    for warning in warnings:
        print(f"[WARN] {warning}")
    if args.strict_extrinsics and warnings:
        failures.extend(warnings)

    if failures:
        print(f"[FAIL] runtime contract check failed: {len(failures)} issue(s)")
        return 1
    print("[OK] runtime contract check passed")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (FileNotFoundError, ValueError, ET.ParseError) as exc:
        print(f"[FAIL] runtime contract check failed: {exc}")
        raise SystemExit(1)
