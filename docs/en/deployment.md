# Policy Deployment Interface

## Ownership

- `osracer` starts the chassis, sensors, SLAM, and navigation.
- `osracer_base` converts `/ackermann_cmd` or `/cmd_vel` to firmware commands.
- `osracer_lab_runtime` records observations or runs a policy.
- `osrcore` executes low-level control and firmware-side motion safety; public
  documentation does not duplicate private hard limits.

## Action Contract

Policy output:

```text
[target_speed_mps, target_steering_rad]
```

ROS 2 output:

```text
ackermann_msgs/msg/AckermannDrive on /ackermann_cmd
```

Base converts the message to:

```text
v <speed_mps> <steering_deg>
```

Initial real-car policy limits are `0.3 m/s` and `0.488 rad`. Base also enforces
the controller capability read for the current connection.

## Observation Contract

The current non-visual policy receives 14 values: position, Euler attitude,
linear velocity, angular velocity, and the previous action. Runtime sources are:

- `/odometry/filtered`
- `/imu_filter`
- `/ackermann_cmd`

`scripts/check_policy_observation_contract.py` validates the exact order.

## Launch

Start the base ROS stack:

```bash
ros2 launch osracer_bringup chassis_ackermann.launch.py
```

Record observations passively:

```bash
ros2 launch osracer_lab_runtime policy_observation_recorder.launch.py \
  output_path:=/tmp/osracer_policy_observations.csv
```

Policy output is disabled by default:

```bash
ros2 launch osracer_lab_runtime policy_inference.launch.py \
  policy_path:=/path/to/policy.pt \
  enabled:=False
```

The node publishes zero speed when observations are missing, stale, non-finite,
or model inference fails.

## Verification

```bash
scripts/validate_osracer_lab.sh runtime-contract
scripts/validate_osracer_lab.sh policy-observation-contract
python3 scripts/policy/policy_replay_summary.py /tmp/policy_replay.csv
```

This interface does not replace vehicle-parameter, sensor-extrinsic,
CameraInfo, or real-car safety acceptance.
