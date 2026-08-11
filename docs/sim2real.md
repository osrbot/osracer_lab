# Sim2Real 与 Jetson

## 流程

1. 在 GPU 服务器训练并导出策略。
2. 在 `osracer_lab` 生成带 manifest 和校验和的部署包。
3. 在 Jetson 验证环境、传感器和部署包。
4. 先记录 observation，完成离线 replay。
5. 参数与外参闭环后，再进行架空和低速落地测试。

## 打包

```bash
python3 scripts/package_jetson_deployment.py \
  --task Isaac-OSRacerVisualRL-v0 \
  --policy /tmp/policy.pt \
  --measured-overlay /tmp/osracer_measured_overlay.json \
  --output-dir /tmp/osracer_deploy_pkg
```

视觉策略必须提供部署分辨率下由 CameraInfo 生成的相机标定。

## Jetson 验证

```bash
sha256sum -c /tmp/osracer_deploy_pkg/SHA256SUMS
scripts/policy/verify_jetson_deployment.py /tmp/osracer_deploy_pkg
scripts/jetson/jetson_environment_report.py \
  --output /tmp/osracer_jetson_environment.json
scripts/jetson/jetson_sensor_preflight.sh
```

采集测量会话：

```bash
scripts/jetson/jetson_measurement_session.sh \
  --camera-topic /rgb/image_raw \
  --camera-info-topic /rgb/camera_info \
  --lidar-topic /scan \
  --imu-topic /imu_filter \
  --odom-topic /odometry/filtered \
  --output-dir /tmp/osracer_measurement_session
```

## ROS 2 策略运行包

14 维状态策略节点属于本仓库，不属于 `osracer`：

```bash
ros2 launch osracer_lab_runtime policy_observation_recorder.launch.py \
  output_path:=/tmp/osracer_policy_observations.csv

ros2 launch osracer_lab_runtime policy_inference.launch.py \
  policy_path:=/path/to/policy.pt \
  enabled:=False
```

只有完成离线 replay 和安全检查后才将 `enabled` 改为 `True`。
视觉策略还需要与训练配置一致的相机 tensor 预处理；当前节点不提供该实现。

## 离线 Replay

```bash
python3 scripts/run_sim2real_replay_pipeline.py \
  --observations /tmp/osracer_policy_observations.csv \
  --policy /path/to/policy.pt \
  --output-dir /tmp/osracer_sim2real_replay
```

## 闭环门槛

- 三仓 runtime contract 通过。
- observation 顺序、缩放和输出单位一致。
- CameraInfo 与传感器外参已测量并应用。
- 输出无 NaN/Inf，离线 replay 不超过限幅。
- observation 过期时节点输出零速度。
- 初次实车限制为 `0.3 m/s` 和 `0.488 rad`。
- 先架空，再低速落地，并保留人工接管。

当前 URDF 与 static TF 外参尚未统一，因此仓库默认 readiness 仍不会给出
“已标定闭环”结论。
