# Current Implementation Status

Updated: 2026-08-11

## Repository Ownership

| Repository | Main-line responsibility |
| --- | --- |
| `osrcore/main` | ESP32 firmware, vehicle profiles, serial protocol, low-level control |
| `osracer_base/main` | ROS 2 chassis driver, public protocol adapter, vehicle runtime profiles |
| `osracer/main` | ROS bringup, SLAM, navigation, simulation, and examples |
| `osracer_lab/main` | Isaac Lab, Sim2Sim, Sim2Real, policy runtime, Jetson measurement tools |

`osracer_lab` contains neither firmware source nor a duplicate Base driver. Policy
inference and observation capture are provided by `ros/osracer_lab_runtime`.

## Upstream Main-line Snapshot

| Repository | Commit |
| --- | --- |
| `osrcore` | `17aa6e0a367f5734c4815d3d3b10c75b0b009116` |
| `osracer_base` | `0168b53dbd0b7d171bf45927cb24d5eacdf7cdc5` |
| `osracer` | `72407a6a157f54ebb63ced09d33a40eac0f0a2c4` |

Machine-readable facts live in `docs/source_authority_snapshot.json`. It records
the selected main-line commits and their generation-time `dirty` state; it does
not authorize publication.

`osracer_lab` does not embed a self-SHA that would become stale as soon as this
change is committed. The Lab baseline is the commit containing this document.

## Implemented Scope

- Isaac Lab training, export, and simulation sensor contract checks.
- MuJoCo Sim2Sim and offline replay of real-car observations.
- Standalone ROS 2 package `osracer_lab_runtime` for 14-value state-policy
  inference and observation recording.
- Jetson environment, sensor, latency, and measurement-session tools under
  `scripts/jetson/`.
- Policy replay, TensorRT build, benchmarking, and deployment verification under
  `scripts/policy/`.
- Three-repository source checks, runtime-contract checks, measurement imports,
  calibration review packs, and Sim2Real readiness checks.

The former first-drive evidence framework, runtime monitor, and duplicate
preflight are not supported interfaces.

## Current Contract

- Firmware protocol: `Proto 1.1`.
- ROS serial link: `/dev/osrbot_base` at `460800` baud.
- Base profile: `red`, schema `1`, wheelbase `0.285 m`.
- Base steering limit: `0.5235987756 rad`.
- Initial real-car policy limits: `0.3 m/s`, `0.488 rad`.
- Policy inputs: `/odometry/filtered`, `/imu_filter`.
- Policy output: `/ackermann_cmd`.
- Default CameraInfo topic: `/rgb/camera_info`.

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
- The current ROS 2 inference node does not implement camera-tensor preprocessing
  for the visual policy.
- Generate `docs/real_car_measurements.json` only for changed hardware, a new
  vehicle, or a sensor reinstallation; it is not a gate for reconfirming the
  current chassis parameters.
- Isaac Lab training, TensorRT builds, and ROS 2 runtime execution require the
  target GPU or Jetson environment; macOS static checks are not hardware acceptance.

The chassis model now uses the confirmed `0.285 m` wheelbase, `0.215 m` track
width, and `0.0425 m` effective wheel radius. Recalibration is required only
after a vehicle, tire, or mechanical-geometry change.
