# OSRacer Hardware Parameters

Updated: 2026-08-15

This is the current hardware and model-parameter inventory for sim2sim,
sim2real, and Jetson deployment work. Current chassis parameters are already
defined and do not require another measurement pass. Controller capabilities
are configured by `osrcore/main` and supplied to Base at connection time;
upper-layer racing, simulation, and TF models remain in OSRacer/Lab. Use
`docs/real_car_measurement_checklist.md` only for changed hardware, a new
vehicle, or installation-specific calibration.
Use `docs/extrinsics_alignment.md` to resolve the current camera, lidar, and IMU frame conflict.

## Source Authority

- Firmware source of truth: `https://github.com/osrbot/osrcore` on `main`.
- Chassis driver and public capability contract:
  `https://github.com/osrbot/osracer_base` on `main`.
- ROS upper-computer, algorithm model, and TF source:
  `https://github.com/osrbot/osracer`.
- This repository owns simulation and policy parameters and checks them against
  the three runtime repositories.
- The current firmware serial interface is `v <vx_m/s> <steer_deg>`,
  `stream sync|legacy|off`, `s/m/r/b` telemetry, and `460800` baud on
  `/dev/osrbot_base` from the ROS side.

## Chassis And Model Parameters

The parameter set is maintained by explicit authority:

| Parameter layer | Current value | Authority | Status |
|---|---|---|---|
| Controller wheelbase and limits | Read at connection time | `vehicle get` Contract 1 | In-memory values for the current Base connection |
| ROS Race wheelbase | `0.285 m` | `osracer_race/config/vehicle.yaml` | Upper-layer algorithm model |
| ROS Race theoretical speed | `4.64 m/s` | same file | Model reference, not a controller limit |
| ROS Race max steering | `0.5235987756 rad` | same file | Upper-layer algorithm reference |
| Effective wheel radius | `0.0425 m` | Approved product specification, ROS Race, and Lab | Model baseline |
| ROS Description/Race/Sim track width | `0.215 m` | `osracer_description`, `osracer_race`, `osracer_sim` | Current vehicle geometry |
| Lab track width | `0.215 m` | `hardware_params.py`, URDF, action config | Aligned with the current vehicle |
| Lab effective wheel radius | `0.0425 m` | `hardware_params.py`, URDF, action config | Aligned with firmware and ROS |
| Lab simulation max speed | `3.0 m/s` | `hardware_params.py` | Training action envelope |
| Lab simulation max steering | `0.488 rad` | `hardware_params.py` | Training action envelope |
| Initial real-car policy clamp | `0.3 m/s` | `hardware_params.py` | Conservative first deployment value |

The four-repository chain now uses the confirmed `0.215 m` track width and
`0.0425 m` effective wheel radius. The `3.0 m/s`, `0.488 rad`, and `0.3 m/s`
values are policy action envelopes and may intentionally remain below vehicle
and firmware limits.

### Public ROS Race References

The following public values define the current vehicle model used by the Race
algorithms and identification workflow:

| Parameter | Current reference |
|---|---:|
| Mass | `3.2 kg` |
| Differential teeth | `40T / 13T` |
| Primary-drive teeth | `48T / 14T` |
| Total reduction | `10.55:1` |
| Motor no-load speed | `11000 RPM` |
| Encoder reference | `1024` lines, single multiplier |
| Theoretical no-load max speed | `4.64 m/s` |
| Minimum turning radius | `0.50 m` |

Wheel radius, reduction, and encoder PPR must remain aligned with the approved
product specification and firmware configuration. Use the
[real-car measurement checklist](real_car_measurement_checklist.md)
again only when hardware changes or a new vehicle profile is introduced.

## Camera

User-supplied AR0234 camera parameters:

| Parameter | Value |
|---|---|
| Model | `DCXG200` |
| Sensor | `AR0234` |
| Shutter | Global shutter |
| Lens | `2.7 mm`, advertised low-distortion / no-distortion |
| Advertised FOV | `130 deg` |
| Resolution | `1920 x 1200` |
| Pixel size | `3 um x 3 um` |
| Frame rate | `90 / 120 fps` |
| Interface | USB2.0 UVC |
| Format | MJPG / YUY2 |
| Power | about `2 W` |
| Supply | `5 V` |
| Module size | `36 mm x 36 mm` |
| Net weight | `59.9-67.5 g` |

Current ROS camera launch uses `usb_cam` on `/dev/video0`, publishes `/rgb/image_raw`
with `frame_id=camera_link`, and configures `640 x 480 @ 120 fps` using
`mjpeg2rgb`.

Important calibration note: AR0234 sensor size from the pixel pitch is about `5.76 mm x 3.6 mm`. A `2.7 mm` pinhole model from that sensor size does not directly produce a `130 deg` horizontal FOV, so the advertised FOV should be treated as a lens-level or diagonal claim until camera calibration confirms the real intrinsics.

IsaacLab visual RL uses a downsampled image tensor, but its pinhole camera focal length and aperture now come from `ar0234_pinhole_camera_cfg()` in `hardware_params.py`. Do not change the trained visual task to the advertised `130 deg` until a checkerboard calibration provides `fx`, `fy`, `cx`, `cy`, and distortion coefficients.

## Lidar

User-supplied 25m lidar parameters:

| Parameter | Value |
|---|---|
| Scan principle | Mechanical rotation |
| Ranging principle | Pulse TOF |
| Horizontal FOV | `270 deg` |
| Range | `>=25 m @ 70% reflectivity`, `>=15 m @ 10% reflectivity` |
| Accuracy | `+/-2 cm` |
| Angular resolution | `0.1 deg / 0.25 deg` options |
| Scan rate | `10 / 20 / 25 / 30 Hz` |
| Sample rate | `28.8 / 36 / 43.2 kHz` options |
| Output | Range, angle, intensity, timestamp |
| Transport | UDP/IP and USB |
| Wavelength | `940 nm` |
| Safety | Class 1 |
| Size | `60 mm x 60 mm x 80 mm` |
| Weight | `160 g` |
| Power | `<=2 W` |
| Supply | `9-36 V` |
| Protection | IP65 |

For sim2sim, lidar is modeled first as a conservative 270-degree planar scan
from `lidar_25m_planar_scan_cfg()`: `0.25 deg`, `10 Hz`, `25 m`, `1081`
rays. Use the real driver timestamps during sim2real replay to catch time
alignment issues before closed-loop tests; switch the scan config to `0.1 deg`
or a faster rate only after the physical unit is configured and measured that
way.

## Real Runtime Interface

Values confirmed from `osracer` `main` upper-computer code and `osrcore` firmware protocol:

| Parameter | Value |
|---|---|
| ROS runtime | `ROS 2 Humble` on `JetPack 6.x / Ubuntu 22.04` |
| Chassis launch | `osracer_bringup chassis_ackermann.launch.py` |
| Serial device | `/dev/osrbot_base` |
| Serial baud | `460800` |
| Command protocol | `v <speed_mps> <steering_deg>` |
| Command watchdog | `0.5 s` |
| Firmware version query timeout | `0.3 s` |
| Firmware version query | `fw version`, logs `OSRCORE ProjectVer` on ROS startup |
| Vehicle capability | Read through `vehicle get` at startup; not published as ROS parameters |
| Ackermann command topic | `/ackermann_cmd` |
| Twist command topic | `/cmd_vel` |
| Runtime odom topic | `/odometry/filtered` |
| Runtime IMU topic | `/imu_filter` |
| Raw magnetometer topic | `/magnetometer_data` |
| RC topic | `/rc_data` |
| IMU serial frame | `i qx qy qz qw ax ay az gx gy gz` |
| Odom serial frame | `o px py pz vx vy vz yaw` |
| Battery display mapping | Controller supplies bounds; Base maps to `0-100%` for display only |

The bridge accepts `AckermannDrive.steering_angle` in radians, clamps it using
the controller capability read for the current connection, then sends steering
to firmware in degrees.
During serial startup it temporarily queries `fw version`, logs the returned
`ProjectVer` when supported by the firmware, restores `stream sync`, and
requests one `s` frame.

Battery voltage and display bounds come from the controller. Base uses them
only to calculate `sensor_msgs/BatteryState.percentage`; this mapping neither
defines battery chemistry nor changes firmware low-voltage protection.

## Public Firmware Contract

Public repositories retain only the sanitized ROS integration contract. Its
authority is Base
`test/fixtures/proto_1_1/firmware_contract.json`:

| Item | Public value |
|---|---|
| Contract schema | `1` |
| Protocol | `1.1` |
| Command | `v` |
| Linear velocity unit | `m/s` |
| Steering-angle unit | `deg` |
| Vehicle capability | `vehicle get`, Contract 1, fixed fields and units |

Firmware source, pins, hardware identity, profile lists, capability values,
NVS layout, controller gains, and calibration are intentionally excluded from
the public Lab. Simulation geometry must come from the public upper-layer model
or real-car measurement, not from private firmware constants.

## Sensor Extrinsics

There is a current source-of-truth conflict that must be resolved before
calibrated sim2real:

| Transform | URDF value `xyz rpy` | Static TF launch value `xyz rpy` |
|---|---|---|
| `base_link -> camera_link` | `0.12323 -0.017229 -0.053395 -1.5708 0 -1.5708` | `0.30 0 0.075 0 0 0` |
| `base_link -> laser` | `-0.082558 -0.017229 0.034095 0 0 0` | `0.10 0 0.13 0 0 0` |
| `base_link -> imu_link` | `0.0417958953212156 -0.0177578126845364 -0.063598843109235 0 0 0` | `0.22 0 0.03 0 0 0` |

Use measured physical mounting or a single generated robot description as the
source of truth. Do not calibrate a camera/lidar/IMU sim2real pipeline against
both sets.
Follow `docs/extrinsics_alignment.md` before enabling strict extrinsic checks.

## Installation-Specific Calibration And Records

The chassis values above are fixed for the current vehicle. The remaining work
is per-vehicle calibration, runtime characterization, and sensor installation:

| Area | Remaining installation or runtime data |
|---|---|
| Per-vehicle calibration | Steering zero, odometry scale, tire wear, and replaced-part records |
| Runtime envelope | Maximum/minimum stable speed, throttle deadband, acceleration and braking response |
| IMU | Model, rate, accel/gyro ranges, magnetometer availability, frame alignment |
| Extrinsics | Camera, lidar, and IMU `xyz + rpy` relative to `base_link` |
| Timing | Serial baud rate, command latency, sensor timestamp source, clock sync method |
| Frame tree | Resolve the URDF vs static TF disagreement for camera, lidar, and IMU |

## Use In The Pipeline

- IsaacLab: keep high-throughput training on the RTX 4080 SUPER and keep these parameters as the reference for task updates.
- MuJoCo: build the second simulator against the same action interface and hardware parameter source.
- Jetson: deploy only exported TorchScript/ONNX/TensorRT policies; do not train on Jetson.
- Real car: run passive logging and offline replay before enabling closed-loop `/ackermann_cmd`.

Check that this parameter source still matches the upper-computer repo:

```bash
python3 scripts/check_runtime_contract.py \
  --osracer-root /path/to/osracer \
  --osracer-base-root /path/to/osracer_base
scripts/validate_osracer_lab.sh sim-sensor-contract
```

After the camera, lidar, and IMU extrinsics are measured and unified, make the
extrinsic check strict:

```bash
python3 scripts/check_runtime_contract.py \
  --osracer-root /path/to/osracer \
  --osracer-base-root /path/to/osracer_base \
  --strict-extrinsics
```
