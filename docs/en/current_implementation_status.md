# Current Implementation Status

Updated: 2026-08-15

## Repository Responsibilities

| Repository | Main-line responsibility |
| --- | --- |
| `osrcore/main` | ESP32 firmware, controller configuration, serial protocol, and low-level control |
| `osracer_base/main` | ROS 2 chassis driver, public capability contract, and connection adaptation |
| `osracer/main` | ROS bringup, upper vehicle model, TF, SLAM, navigation, and simulation |
| `osracer_lab/main` | Isaac Lab, Sim2Sim, Sim2Real, policy runtime, and Jetson measurement tools |

`osracer_lab` contains neither firmware source nor a duplicate Base driver.
Policy inference and observation capture are provided by
`ros/osracer_lab_runtime`.

## Implemented Scope

- Isaac Lab training, export, and simulation sensor contract checks.
- MuJoCo Sim2Sim and offline replay of real-car observations.
- Standalone 14-value state-policy ROS 2 package `osracer_lab_runtime`:
  - `policy_inference`
  - `policy_observation_recorder`
- Jetson environment, sensor, latency, and measurement-session tools.
- Policy replay, TensorRT build, benchmarking, and deployment verification.
- Three-repository source checks, runtime-contract checks, measurement imports,
  calibration review packs, and Sim2Real readiness checks.

## Current Runtime Contract

- Firmware protocol: Proto 1.1.
- Vehicle capability: `vehicle get` Contract 1, read and bound by Base for each
  connection.
- ROS serial link: `/dev/osrbot_base` at `460800` baud.
- ROS Race upper model: `0.285 m` wheelbase and `0.5235987756 rad` steering
  reference.
- Lab model: `0.215 m` track width and `0.0425 m` effective wheel radius.
- Initial real-car policy limits: `0.3 m/s`, `0.488 rad`.
- Policy inputs: `/odometry/filtered`, `/imu_filter`.
- Policy output: `/ackermann_cmd`.
- Default CameraInfo topic: `/rgb/camera_info`.

Controller capabilities are not published as ROS parameters or ordinary
topics. The upper Race/Sim/Lab model and TF remain ROS-side configuration and
do not overwrite controller capabilities.

## Verification

Use clean main-line worktrees:

```bash
export OSRCORE_ROOT=/path/to/osrcore-main
export OSRACER_BASE_ROOT=/path/to/osracer_base-main
export OSRACER_ROOT=/path/to/osracer-main

scripts/validate_osracer_lab.sh static
scripts/validate_osracer_lab.sh source-authority
scripts/validate_osracer_lab.sh source-authority-snapshot
scripts/validate_osracer_lab.sh runtime-contract
scripts/validate_osracer_lab.sh policy-observation-contract \
  --task Isaac-OSRacerVisualRL-v0
npm run docs:build
```

## Open Gates

- Camera, lidar, and IMU extrinsics still differ between URDF and static TF.
- The current ROS 2 inference node does not implement camera-tensor
  preprocessing for the visual policy.
- Generate `docs/real_car_measurements.json` only for changed hardware, a new
  vehicle, or a sensor reinstallation.
- Isaac Lab training, TensorRT builds, and ROS 2 runtime execution require the
  target GPU or Jetson environment; macOS static checks are not hardware
  acceptance.

The upper model uses the confirmed `0.285 m` wheelbase, `0.215 m` track width,
and `0.0425 m` effective wheel radius. Recalibration is required only after a
vehicle, tire, or mechanical-geometry change.
