# Sim2Real and Jetson

## Workflow

1. Train and export the policy on a GPU server.
2. Create a checksummed deployment package in `osracer_lab`.
3. Verify the environment, sensors, and package on Jetson.
4. Record observations and complete offline replay.
5. Run suspended-wheel and low-speed floor tests only after parameter and
   extrinsic gates pass.

## Package

```bash
python3 scripts/package_jetson_deployment.py \
  --task Isaac-OSRacerVisualRL-v0 \
  --policy /tmp/policy.pt \
  --measured-overlay /tmp/osracer_measured_overlay.json \
  --output-dir /tmp/osracer_deploy_pkg
```

Visual policies require CameraInfo-derived calibration at the deployed resolution.

## Jetson Verification

```bash
sha256sum -c /tmp/osracer_deploy_pkg/SHA256SUMS
scripts/policy/verify_jetson_deployment.py /tmp/osracer_deploy_pkg
scripts/jetson/jetson_environment_report.py \
  --output /tmp/osracer_jetson_environment.json
scripts/jetson/jetson_sensor_preflight.sh
```

Collect a measurement session:

```bash
scripts/jetson/jetson_measurement_session.sh \
  --camera-topic /rgb/image_raw \
  --camera-info-topic /rgb/camera_info \
  --lidar-topic /scan \
  --imu-topic /imu_filter \
  --odom-topic /odometry/filtered \
  --output-dir /tmp/osracer_measurement_session
```

## ROS 2 Policy Runtime

The 14-value state-policy nodes belong to this repository, not `osracer`:

```bash
ros2 launch osracer_lab_runtime policy_observation_recorder.launch.py \
  output_path:=/tmp/osracer_policy_observations.csv

ros2 launch osracer_lab_runtime policy_inference.launch.py \
  policy_path:=/path/to/policy.pt \
  enabled:=False
```

Set `enabled:=True` only after offline replay and safety checks.
Visual policies additionally need camera-tensor preprocessing that matches
training; the current node does not provide it.

## Offline Replay

```bash
python3 scripts/run_sim2real_replay_pipeline.py \
  --observations /tmp/osracer_policy_observations.csv \
  --policy /path/to/policy.pt \
  --output-dir /tmp/osracer_sim2real_replay
```

## Closed-Loop Gates

- The three-repository runtime contract passes.
- Observation order, scaling, and output units match training.
- CameraInfo and sensor extrinsics are measured and applied.
- Offline output is finite and remains within clamps.
- Stale observations produce a zero-speed command.
- Initial limits are `0.3 m/s` and `0.488 rad`.
- Test on blocks before low-speed floor driving and retain manual override.

URDF and static-TF extrinsics are not yet unified, so the default readiness
result does not claim calibrated closed-loop Sim2Real.
