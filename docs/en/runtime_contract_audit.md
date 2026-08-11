# Four-Repository Runtime Contract Audit

Updated: 2026-08-11

## Authorities

The approved vehicle specification is the physical source of truth. Each
repository owns only the runtime projection listed below. Repeated values must
remain aligned through contract checks and must not evolve independently.

| Contract | Authority |
| --- | --- |
| Firmware protocol, ProfileID, schema, effective wheel radius, reduction, encoder | `osrcore/main` |
| Chassis driver, wheelbase, ROS limits, frames, battery display map | `osracer_base/main` |
| Exact Base dependency, ROS bringup, Description/Race/Sim public geometry, topics | `osracer/main` |
| Policies, measurements, simulation geometry, deployment preparation | `osracer_lab/main` |

## One-Way Dependency Chain

1. `osrcore/main` owns firmware profiles, Proto 1.1, effective wheel radius,
   gear ratio, and encoder parameters. Private source and product parameters
   are not copied to public repositories.
2. `osracer_base/main` owns the sanitized host contract, chassis driver, and
   ROS vehicle runtime parameters such as wheelbase, speed ceiling, steering,
   and frames.
3. `osracer/main` pins an exact Base commit, loads the matching profile, and
   owns bringup, public Description/Race/Sim geometry, and ROS packages.
4. `osracer_lab/main` consumes only public upstream interfaces. Local
   maintenance may inspect private Core read-only; public CI never reads or
   copies private firmware source.

Dependencies and capabilities flow only in this direction. CI validates the
chain and does not copy business code between repositories.

## Matched Values

| Item | Current value |
| --- | --- |
| Serial link | `/dev/osrbot_base`, `460800` baud |
| Firmware protocol | `Proto 1.1` |
| Motion command | `v <speed_mps> <steering_deg>` |
| Base profile | `red`, schema `1` |
| Wheelbase | `0.285 m` |
| Track width | `0.215 m` |
| Effective wheel radius | `0.0425 m` |
| Base steering limit | `0.5235987756 rad` |
| Policy steering limit | `0.488 rad` |
| Command watchdog | `0.5 s` |
| Firmware version timeout | `0.3 s` |
| Policy inputs | `/odometry/filtered`, `/imu_filter` |
| Policy output | `/ackermann_cmd` |
| Camera runtime | `/dev/video0`, `640 x 480 @ 120 fps`, `mjpeg2rgb` |

The `osracer` chassis launch loads
`osracer_base/config/vehicles/red.yaml`; wheelbase, speed, and steering limits are
not duplicated in the integration repository. Base converts Ackermann radians
to the firmware command's degree unit.

## Known Differences

- Camera, lidar, and IMU extrinsics differ between URDF and static TF.
- An advertised camera field of view does not replace CameraInfo calibration at
  the deployed resolution.

These differences block a calibrated Sim2Real claim, not the repository split.

Current chassis geometry is not an open measurement. Lab shared parameters,
Isaac action kinematics, the MuJoCo model, and URDF track geometry use the
confirmed `0.285/0.215/0.0425 m` baseline.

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
