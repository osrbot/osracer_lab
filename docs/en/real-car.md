# Real-Car Parameters

This page records the current vehicle model, public ROS contract, and
installation-specific calibration work. Controller capabilities are configured
by private `osrcore/main` and supplied to Base at connection time. Profile
lists, capability values, firmware pins, controller gains, and storage details
are not copied into the public repository.

## Confirmed Software Interfaces

| Item | Current value |
|---|---|
| Firmware authority | `osrbot/osrcore` `main` |
| ROS chassis | `osrbot/osracer_base` `main` |
| ROS upper computer | `osrbot/osracer` `main` |
| Jetson / ROS | JetPack 6.x / Ubuntu 22.04, ROS 2 Humble |
| Serial | `/dev/osrbot_base @ 460800` |
| Command | `v <speed_mps> <steering_deg>` |
| Startup stream | `stream sync` |
| Firmware query | `fw version` |

## Public Firmware Contract

| Item | Public value |
|---|---|
| Contract schema | `1` |
| Protocol | `1.1` |
| Linear velocity unit | `m/s` |
| Steering-angle unit | `deg` |
| Vehicle capability | `vehicle get` Contract 1 with fixed fields and units |

Firmware pins, hardware identity, NVS layout, controller gains, calibration,
and hard limits are outside the public Lab contract.

## Current Vehicle And Software Parameters

| Item | Current value | Status |
|---|---:|---|
| ROS Race wheelbase | `0.285 m` | Upper-layer algorithm model |
| ROS Race theoretical speed / steering reference | `4.64 m/s` / `0.5235987756 rad` | Upper-layer values, not controller limits |
| ROS Description/Race/Sim track / wheel radius | `0.215 m` / `0.0425 m` | Current vehicle model values |
| Lab track / effective wheel radius | `0.215 m` / `0.0425 m` | Parameters, action model, and URDF are aligned |
| Lab simulation max steering | `0.488 rad` | Training action envelope |
| Initial real-car policy clamp | `0.3 m/s` | Conservative first deployment value |

The current vehicle does not require another track/radius measurement. Policy
action envelopes may remain lower than vehicle limits.

## Installation-Specific Calibration And Records

Use the [real-car parameter fill sheet](real_car_parameter_fill_sheet.md).

| Priority | Parameter | Purpose |
|---:|---|---|
| 1 | Per-vehicle steering zero, odometry scale, and part-change records | NVS calibration and maintenance |
| 2 | Maximum/minimum stable speed and acceleration/braking delay | Application operating envelope |
| 3 | Camera intrinsics | Visual Sim2Real |
| 4 | Camera, lidar, and IMU extrinsics | Sensor fusion |
| 5 | Serial latency and sensor timestamps | Closed loop and replay |

The formal upper-layer model uses the confirmed `0.0425 m` effective wheel radius.

## Extrinsics Conflict

URDF and static TF currently disagree for `base_link -> camera_link`,
`base_link -> laser`, and `base_link -> imu_link`. Calibration must select one
authority. See [Extrinsics Alignment](extrinsics_alignment.md).
