# OSRacer Real-Car Measurement Checklist

Use this checklist after changed hardware, a new vehicle, or a sensor
reinstallation. Current chassis parameters are already defined. Keep raw notes,
photos, and logs with each new calibration.
Use `docs/extrinsics_alignment.md` for the camera, lidar, and IMU frame
alignment procedure.

## Current Vehicle Baseline

| Item | Value | Source |
|---|---|---|
| Wheelbase | `0.285 m` | ROS Race, URDF, and Lab action config |
| ROS Race theoretical speed | `4.64 m/s` | Upper-layer model reference, not a controller limit |
| ROS Description/Race/Sim track / wheel radius | `0.215 / 0.0425 m` | Current vehicle model values |
| Lab track / effective wheel radius | `0.215 / 0.0425 m` | Shared parameters, action model, and URDF are aligned |
| Simulation max steering | `0.488 rad` | IsaacLab action envelope |
| ROS Race steering reference | `0.5235987756 rad` | Upper-layer algorithm model |
| Controller runtime capability | Read at startup | `vehicle get` Contract 1 |
| First real-car speed clamp | `0.3 m/s` | deployment/runbook convention |
| Chassis serial | `/dev/osrbot_base @ 460800` | Base driver and `osracer` launch |
| Command protocol | `v <speed_mps> <steering_deg>` | `osracer_base/chassis_driver.py` |
| Camera | AR0234, global shutter, `2.7 mm`, advertised `130 deg` | user-supplied camera spec |
| Lidar | 270 deg mechanical pulse-TOF, `>=25 m`, Class 1 | user-supplied lidar spec |

`0.215 / 0.0425 m` is the current baseline. Another geometry session is not
required to choose these values.

Create the machine-readable measurement file before updating calibrated sim parameters:

Generate a field pack for manual measurements and evidence files:

```bash
MEASUREMENT_PACK_OUTPUT=/tmp/osracer_real_measurement_pack \
  scripts/validate_osracer_lab.sh measurement-pack
```

A combined Jetson evidence session can collect sensor topic rates and serial query latency in one directory:

```bash
cd ~/osracer_ws/osracer_lab
scripts/jetson/jetson_measurement_session.sh \
  --output-dir /tmp/osracer_measurement_session \
  --camera-topic /rgb/image_raw \
  --lidar-topic /scan \
  --imu-topic /imu_filter \
  --odom-topic /odometry/filtered \
  --camera-info-topic /rgb/camera_info
# The session includes sensor preflight, Jetson environment, serial latency,
# and one CameraInfo sample when /rgb/camera_info is available.
cd ~/osracer_ws/osracer_lab
scripts/validate_osracer_lab.sh measurement-seed
MEASUREMENTS_FILE=docs/real_car_measurements.json \
MEASUREMENT_SESSION_FILE=/tmp/osracer_measurement_session/measurement_session.json \
  scripts/validate_osracer_lab.sh import-measurement-session
```

Or run the individual import steps:

```bash
scripts/validate_osracer_lab.sh measurement-seed
  # Seeds repo-confirmed baud rate and source metadata only.
# Fill every required value and source field with real measurements.
MEASUREMENTS_FILE=docs/real_car_measurements.json \
  scripts/validate_osracer_lab.sh measurement-gap
MEASUREMENTS_FILE=docs/real_car_measurements.json \
  scripts/validate_osracer_lab.sh real-measurements
MEASUREMENTS_FILE=docs/real_car_measurements.json \
  scripts/validate_osracer_lab.sh sim2real-readiness
```

After running `scripts/jetson/jetson_sensor_preflight.sh` from `osracer_lab` on
the Jetson, attach its topic-rate evidence to the measurement file:

```bash
MEASUREMENTS_FILE=docs/real_car_measurements.json \
SENSOR_SUMMARY_FILE=/tmp/osracer_sensor_preflight/sensor_summary.json \
  scripts/validate_osracer_lab.sh import-sensor-preflight
```

`import-sensor-preflight` only completes `sensor_timestamp_sync_method` when the
required camera, lidar, IMU, and odom topics are present and have parsed rates.
It does not fill IMU ranges, extrinsics, serial latency, or physical dynamics.

After stopping any node that owns `/dev/osrbot_base`, measure serial query
latency from `osracer_lab` and import it:

```bash
cd ~/osracer_ws/osracer_lab
scripts/jetson/serial_latency_probe.py --output /tmp/osracer_serial_latency.json
cd ~/osracer_ws/osracer_lab
MEASUREMENTS_FILE=docs/real_car_measurements.json \
SERIAL_LATENCY_FILE=/tmp/osracer_serial_latency.json \
  scripts/validate_osracer_lab.sh import-serial-latency
```

`measurement-seed` writes only repo-confirmed facts and collection metadata. It
does not invent mass, steering, speed, IMU range, latency, or extrinsic values.
The seeded baud rate is intentionally not enough to pass the serial latency
measurement gate.

The readiness gate only counts an item as complete when `value` and `source` are
non-empty and `value` matches the template `expected_format`. Keep
`docs/real_car_measurements.json` local if it contains lab notes, serials, or
other non-public details.

Generate a review pack before writing measured values back into source files:

```bash
MEASUREMENTS_FILE=docs/real_car_measurements.json \
  scripts/validate_osracer_lab.sh calibration-review-pack
CALIBRATION_REVIEW_PACK=/tmp/osracer_calibration_review_pack \
  scripts/validate_osracer_lab.sh calibration-review-pack-verify
```

The review pack contains validation results, the calibration plan, a measured
overlay for offline sim/replay, sim2real readiness gates, and copied text evidence
from the combined measurement session when those files are referenced in the
measurement JSON. Run `calibration-review-pack-verify` after copying the pack.
Treat it as the review record for deciding whether any source write-back is approved.

## Record After Changed Hardware Or Installation Calibration

| Area | Parameter | Unit / Format | Suggested method | Current status |
|---|---|---|---|---|
| Mass | Front/rear weight distribution | kg or percent | Two-scale axle measurement | missing |
| Steering | Steering zero offset and deadband | deg or rad | Sweep small commands around zero | missing |
| Steering | Step response delay and settling time | s | Record command timestamp plus video/encoder/IMU response | missing |
| Motor / ESC | True max speed | m/s | Straight low-risk run, logged odom/video | missing |
| Motor / ESC | Minimum stable speed | m/s | Increment speed commands on lifted and ground tests | missing |
| Motor / ESC | Throttle deadband and acceleration/brake delay | command units, s | Step command logs with wheel tachometer/odom | missing |
| IMU | Model | part number | Board BOM or authorized device report | missing |
| IMU | Sample rate | Hz | Measured ROS topic rate or authorized device report | missing |
| IMU | Accel/gyro ranges | g, deg/s or rad/s | Authorized device report or datasheet | missing |
| IMU | Magnetometer availability and calibration state | yes/no, notes | ROS topic and firmware command check | missing |
| Camera | Intrinsics and distortion at deployed resolution | fx/fy/cx/cy, model, coeffs | Checkerboard or AprilTag calibration with AR0234 camera | missing |
| Timing | Serial command latency | s | Timestamp ROS publish to firmware echo/effect | missing |
| Timing | Sensor timestamp source and clock sync | description | Driver/firmware inspection | missing |
| Extrinsics | `base_link -> camera_link` | xyz rpy, meters/radians | Measure mount or calibrate; resolve URDF vs static TF | conflicting |
| Extrinsics | `base_link -> laser` | xyz rpy, meters/radians | Measure mount or calibrate; resolve URDF vs static TF | conflicting |
| Extrinsics | `base_link -> imu_link` | xyz rpy, meters/radians | Measure mount or calibrate; resolve URDF vs static TF | conflicting |

## Minimum First-Pass Commands

Record real topic rates:

```bash
ros2 topic hz /odometry/filtered
ros2 topic hz /imu_filter
ros2 topic hz /rgb/image_raw
```

Calibrate AR0234 intrinsics before visual sim2real:

```bash
# Record checkerboard/AprilTag images at the deployed camera resolution.
# If the combined measurement session was not used, export the resulting ROS
# CameraInfo message as JSON/YAML.
ros2 topic echo --once /rgb/camera_info > /tmp/osracer_camera_info.yaml

MEASUREMENTS_FILE=docs/real_car_measurements.json \
  CAMERA_INFO_FILE=/tmp/osracer_camera_info.yaml \
  scripts/validate_osracer_lab.sh import-camera-info
MEASUREMENTS_FILE=docs/real_car_measurements.json \
  MEASURED_OVERLAY_OUTPUT=/tmp/osracer_measured_overlay.json \
  scripts/validate_osracer_lab.sh measured-overlay
MEASURED_OVERLAY_FILE=/tmp/osracer_measured_overlay.json \
  scripts/validate_osracer_lab.sh camera-calibration-overlay
```

The overlay gate defaults to the ROS camera runtime resolution in
`hardware_params.py` (`640x480`). Do not use the advertised `130 deg` FOV as a
substitute for measured `fx`, `fy`, `cx`, `cy`, and distortion coefficients.

Record passive policy observations:

```bash
ros2 launch osracer_lab_runtime policy_observation_recorder.launch.py \
  output_path:=/tmp/osracer_policy_observations.csv \
  rate_hz:=10.0
```

Export the shared hardware parameter JSON after each update:

```bash
python3 scripts/export_hardware_params.py --output /tmp/osracer_hardware_params.json
```

## Update Rule

Only move a value from `missing` or `conflicting` into the simulation control
path after it has a measurement note and a matching repo parameter update.
