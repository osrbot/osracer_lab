# Four-Repository Runtime Contract Audit

Updated: 2026-08-15

## Authorities

The approved product specification is the physical source of truth. Each
repository maintains only its runtime projection, and repeated values must
remain aligned through contract checks.

| Contract | Authority |
| --- | --- |
| Firmware protocol, controller capabilities, sensing, and low-level control | `osrcore/main` |
| ROS 2 chassis driver, public capability contract, and connection adaptation | `osracer_base/main` |
| Exact Base dependency, bringup, upper vehicle model, TF, and ROS functions | `osracer/main` |
| Policies, measurements, simulation model, and deployment preparation | `osracer_lab/main` |

## One-Way Dependency Chain

1. `osrcore/main` configures vehicle capabilities and supplies them through
   Proto 1.1 `vehicle get` Contract 1. Private source, profile lists, and exact
   capability values are not copied into public repositories.
2. `osracer_base/main` owns the anonymous public contract and chassis driver.
   On every connection it validates firmware, Profile/Schema, and vehicle
   capabilities, then binds wheelbase, directional speed limits, steering
   limit, and battery display bounds only in memory for that connection.
3. `osracer/main` pins an exact Base commit and owns ROS bringup, the Race/Sim
   upper model, Description, TF, and application packages. It no longer loads a
   Base vehicle YAML file.
4. `osracer_lab/main` consumes public upstream interfaces and maintains the
   upper model needed by simulation and policy development.

TF is outside the controller capability contract. Sensor installation, frame
names, and static transforms remain under ROS Description and launch control.

## Matched Interfaces And Upper Model

| Item | Current value |
| --- | --- |
| Serial link | `/dev/osrbot_base`, `460800` baud |
| Firmware protocol | Proto 1.1 |
| Motion command | `v <speed_mps> <steering_deg>` |
| Vehicle capability | `vehicle get` Contract 1 |
| ROS Race wheelbase | `0.285 m` |
| ROS/Lab track width | `0.215 m` |
| ROS/Lab effective wheel radius | `0.0425 m` |
| ROS Race steering reference | `0.5235987756 rad` |
| Policy steering limit | `0.488 rad` |
| Command watchdog | `0.5 s` |
| Firmware version timeout | `0.3 s` |
| Policy inputs | `/odometry/filtered`, `/imu_filter` |
| Policy output | `/ackermann_cmd` |
| Camera runtime | `/dev/video0`, `640 x 480 @ 120 fps`, `mjpeg2rgb` |

Base uses controller-reported capabilities to protect the current connection.
Race, Sim, and Lab values form the upper algorithm model. Users may tune that
model without changing controller capabilities through ROS parameters.

## Known Differences

- Camera, lidar, and IMU extrinsics differ between URDF and static TF.
- An advertised camera field of view does not replace CameraInfo calibration at
  the deployed resolution.

These differences block a calibrated Sim2Real claim, not the chassis connection
contract.

## Verification

```bash
export OSRCORE_ROOT=/path/to/osrcore-main
export OSRACER_BASE_ROOT=/path/to/osracer_base-main
export OSRACER_ROOT=/path/to/osracer-main

scripts/validate_osracer_lab.sh source-authority
scripts/validate_osracer_lab.sh source-authority-snapshot
scripts/validate_osracer_lab.sh runtime-contract
scripts/validate_osracer_lab.sh policy-observation-contract \
  --task Isaac-OSRacerVisualRL-v0
```
