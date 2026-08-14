# OSRacer Real-Car Parameter Fill Sheet

Updated: 2026-08-15

Use this sheet for calibrated Sim2Sim, Sim2Real, Jetson regression, and future
hardware-change records. Current chassis parameters are already defined.

## Entry Rules

- Controller capabilities follow `osrcore/main` configuration and the runtime
  contract.
- ROS racing, simulation, and TF model parameters remain in OSRacer/Lab.
- A policy action envelope may remain below vehicle limits but must not redefine
  physical vehicle parameters.
- A device rating comes from product information and must remain separate from
  installed configuration and calibration evidence.
- New method/date/evidence fields are required only for changed hardware, a new
  vehicle profile, or installation-specific calibration.
- Writing a result back to firmware, ROS models, or Lab requires a separate review;
  completing this sheet does not apply parameters automatically.

## Authority

| Area | Source |
|---|---|
| Firmware behavior | `osrbot/osrcore` `main` |
| Chassis driver and public capability contract | `osrbot/osracer_base` `main` |
| ROS upper computer, algorithm model, and TF | `osrbot/osracer` `main` |
| Simulation and policy | `osrbot/osracer_lab` |
| Machine-readable template | `docs/real_car_measurements.template.json` |

## Current Parameters

### Chassis, ROS, And Simulation

| Parameter | Current value | Source | Status |
|---|---:|---|---|
| ROS Race wheelbase | `0.285 m` | `osracer_race/config/vehicle.yaml` | Upper-layer model value |
| ROS Race theoretical speed | `4.64 m/s` | same file | Model reference, not a controller limit |
| ROS Race steering reference | `0.5235987756 rad` | same file | Upper-layer model value |
| Effective wheel radius | `0.0425 m` | Approved product specification, ROS Race, and Lab | Model baseline |
| ROS Description/Race/Sim track width | `0.215 m` | `osracer_description` / `osracer_race` / `osracer_sim` | Current vehicle value |
| Lab track width | `0.215 m` | `hardware_params.py`, URDF, action config | Aligned |
| Lab effective wheel radius | `0.0425 m` | `hardware_params.py`, URDF, action config | Aligned |
| Lab simulation max speed | `3.0 m/s` | `hardware_params.py` | Training action envelope |
| Lab simulation max steering | `0.488 rad` | `hardware_params.py` | Training action envelope |
| Initial real-car policy clamp | `0.3 m/s` | `hardware_params.py` | Conservative first deployment value |

`0.215 m / 0.0425 m` is the current vehicle baseline and does not require
another measurement before use.

### ROS Race Reference Parameters

| Parameter | Current value | Status |
|---|---:|---|
| Mass | `3.2 kg` | Current vehicle-model value |
| Differential / primary drive | `40T/13T`, `48T/14T` | Current mechanical configuration |
| Total reduction | `10.55:1` | Aligned with the approved product specification and firmware configuration |
| Motor no-load speed | `11000 RPM` | Current motor parameter |
| Encoder | `1024` lines, single multiplier | Aligned with the approved product specification and firmware configuration |
| Theoretical no-load max speed | `4.64 m/s` | Current ROS model calculation |
| Minimum turning radius | `0.50 m` | Current Ackermann model value |

### Runtime Interface

| Parameter | Current value |
|---|---|
| ROS / platform | ROS 2 Humble, JetPack 6.x / Ubuntu 22.04 |
| Serial | `/dev/osrbot_base @ 460800` |
| Command | `v <speed_mps> <steering_deg>` |
| Startup stream | `stream sync` |
| Firmware query timeout | `0.3 s` |
| Ackermann / Twist | `/ackermann_cmd`, `/cmd_vel` |
| Odom / IMU | `/odometry/filtered`, `/imu_filter` |
| Battery display | Controller reports voltage and display bounds; Base maps them to a percentage |

### Public Firmware Contract

| Parameter | Current value |
|---|---|
| Contract schema / protocol | `1 / 1.1` |
| Command units | `m/s`, `deg` |
| Vehicle capability | `vehicle get` Contract 1; fixed fields and units, values not public |

Private firmware source, pins, hardware identity, NVS, controller gains,
calibration, and hard limits are intentionally not prefilled here.

### Device-Rated Parameters

| Device | Rated information | Still required |
|---|---|---|
| Camera | DCXG200 / AR0234, global shutter, `1920 x 1200`, `90/120 fps`, `2.7 mm` lens | Real CameraInfo, distortion, exposure, deployed resolution and rate |
| Lidar | `270 deg`, 25 m class, `0.1/0.25 deg`, `10/20/25/30 Hz` | Exact model, active mode, topic, frame, scan direction and timestamp source |

### Current Extrinsic Candidates Conflict

| Transform | URDF `xyz rpy` | Static TF `xyz rpy` |
|---|---|---|
| `base_link -> camera_link` | `0.12323 -0.017229 -0.053395 -1.5708 0 -1.5708` | `0.30 0 0.075 0 0 0` |
| `base_link -> laser` | `-0.082558 -0.017229 0.034095 0 0 0` | `0.10 0 0.13 0 0 0` |
| `base_link -> imu_link` | `0.0417958953212156 -0.0177578126845364 -0.063598843109235 0 0 0` | `0.22 0 0.03 0 0 0` |

Both sets are candidates only. Neither may become the formal extrinsic source
without measurement evidence.

## Fill Only For Changed Hardware Or Installation Calibration

### Per-Vehicle Runtime And Part-Change Records

| Parameter | Fill value | Method / evidence |
|---|---|---|
| Front / rear axle weight |  |  |
| Tire, gear, motor, or encoder replacement information |  |  |
| Surface and slip notes |  |  |
| Maximum / minimum stable speed |  |  |
| Acceleration / braking delay |  |  |

### Steering And Odometry

| Parameter | Fill value | Method / evidence |
|---|---|---|
| Steering zero / deadband / response time |  |  |
| Effective ticks per wheel revolution / odom scale |  |  |
| Straight and turning odometry error |  |  |

### Sensors And Calibration

| Parameter | Fill value | Method / evidence |
|---|---|---|
| IMU model, rate, ranges, filtering, and frame |  |  |
| Camera `fx fy cx cy`, distortion, reprojection error |  |  |
| Camera deployed resolution, fps, exposure, and timestamp source |  |  |
| Lidar model, scan direction, angular resolution, rate, and timestamp |  |  |
| `base_link -> camera_link` `xyz + rpy` |  |  |
| `base_link -> laser` `xyz + rpy` |  |  |
| `base_link -> imu_link` `xyz + rpy` |  |  |
| Serial mean / p95 latency |  |  |
| Sensor timestamp source and clock synchronization |  |  |

## Minimum Acceptance Order

1. Align Lab with the current vehicle `0.215 m / 0.0425 m` values; do not retain
   the stale values as alternatives.
2. Complete CameraInfo, lidar runtime settings, and all three sensor extrinsics.
3. Create a new measurement record only for changed hardware, a new vehicle, or
   a reinstalled sensor.
4. Apply parameter changes to the owning repository only after calibration review.
