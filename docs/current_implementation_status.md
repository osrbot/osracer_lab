# 当前实现状态

更新日期：2026-08-11

## 仓库职责

| 仓库 | 主线职责 |
| --- | --- |
| `osrcore/main` | ESP32 固件、车型 Profile、串口协议与底层控制 |
| `osracer_base/main` | ROS 2 底盘驱动、公共协议适配与车型运行参数 |
| `osracer/main` | ROS bringup、SLAM、导航、仿真和示例功能包 |
| `osracer_lab/main` | Isaac Lab、Sim2Sim、Sim2Real、策略运行和 Jetson 测量工具 |

`osracer_lab` 不包含固件源码，也不复制 Base 底盘驱动。策略推理和
observation 记录由本仓库的 `ros/osracer_lab_runtime` 提供。

## 上游主线快照

| 仓库 | Commit |
| --- | --- |
| `osrcore` | `17aa6e0a367f5734c4815d3d3b10c75b0b009116` |
| `osracer_base` | `0168b53dbd0b7d171bf45927cb24d5eacdf7cdc5` |
| `osracer` | `72407a6a157f54ebb63ced09d33a40eac0f0a2c4` |

机器可读事实保存在 `docs/source_authority_snapshot.json`。该文件记录所选
主线提交及其生成时的 `dirty` 状态，不代表自动发布或推送授权。

`osracer_lab` 不在自身文档中嵌入会因本次提交立即过期的 self-SHA；当前 Lab
基线就是包含本文件的提交。

## 已实现能力

- Isaac Lab 训练、导出和仿真传感器契约检查。
- MuJoCo Sim2Sim 和实车 observation 离线 replay。
- 独立的 14 维状态策略 ROS 2 包 `osracer_lab_runtime`：
  - `policy_inference`
  - `policy_observation_recorder`
- Jetson 环境、传感器、时延和 measurement session 工具：
  `scripts/jetson/`。
- 策略 replay、TensorRT 构建、性能检查和部署包校验：
  `scripts/policy/`。
- 三仓来源检查、运行契约检查、参数测量导入、标定 review pack 和
  Sim2Real readiness 检查。

已删除的旧 first-drive gate、runtime monitor 和重复 preflight 不再是受控
接口；实车验收由项目测试方案直接记录，不在仓库中维护重复证据框架。

## 当前契约

- 固件协议：`Proto 1.1`。
- ROS 串口：`/dev/osrbot_base`，`460800` baud。
- Base Profile：`red`，schema `1`，轴距 `0.285 m`。
- Base 最大转角：`0.5235987756 rad`。
- 策略实车初始限幅：`0.3 m/s`、`0.488 rad`。
- 策略输入话题：`/odometry/filtered`、`/imu_filter`。
- 策略输出话题：`/ackermann_cmd`。
- CameraInfo 默认话题：`/rgb/camera_info`。

## 验证

使用三个干净主线工作树：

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

## 尚未闭环

- URDF 与 static TF 中的相机、雷达和 IMU 外参仍不一致。
- 当前 ROS 2 推理节点不实现视觉策略的相机 tensor 预处理。
- `docs/real_car_measurements.json` 只在换件、新车型或重新安装传感器时生成，
  不作为当前底盘参数再次确认的门槛。
- Isaac Lab 训练、TensorRT 构建和 ROS 2 节点运行仍须在对应 GPU/Jetson
  环境验证；macOS 静态检查不能替代硬件验收。

当前底盘模型已经使用确认值：`0.285 m` 轴距、`0.215 m` 轮距和
`0.0425 m` 有效轮半径；只有车型、轮胎或机械结构变化时才重新标定。
