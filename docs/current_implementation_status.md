# 当前实现状态

更新日期：2026-08-15

## 仓库职责

| 仓库 | 主线职责 |
| --- | --- |
| `osrcore/main` | ESP32 固件、控制器配置、串口协议与底层控制 |
| `osracer_base/main` | ROS 2 底盘驱动、公共能力合同与连接期适配 |
| `osracer/main` | ROS bringup、上层车辆模型、TF、SLAM、导航和仿真 |
| `osracer_lab/main` | Isaac Lab、Sim2Sim、Sim2Real、策略运行和 Jetson 测量工具 |

`osracer_lab` 不包含固件源码，也不复制 Base 底盘驱动。策略推理和
observation 记录由 `ros/osracer_lab_runtime` 提供。

## 已实现能力

- Isaac Lab 训练、导出和仿真传感器契约检查。
- MuJoCo Sim2Sim 和实车 observation 离线 replay。
- 独立的 14 维状态策略 ROS 2 包 `osracer_lab_runtime`：
  - `policy_inference`
  - `policy_observation_recorder`
- Jetson 环境、传感器、时延和 measurement session 工具。
- 策略 replay、TensorRT 构建、性能检查和部署包校验。
- 三仓来源检查、运行契约检查、参数测量导入、标定 review pack 和
  Sim2Real readiness 检查。

## 当前运行合同

- 固件协议：Proto 1.1。
- 车辆能力：`vehicle get` Contract 1，每次连接由 Base 读取并绑定在内存中。
- ROS 串口：`/dev/osrbot_base`，`460800` baud。
- ROS Race 上层模型：轴距 `0.285 m`，转向参考 `0.5235987756 rad`。
- Lab 模型：轮距 `0.215 m`，有效轮半径 `0.0425 m`。
- 策略实车初始限幅：`0.3 m/s`、`0.488 rad`。
- 策略输入话题：`/odometry/filtered`、`/imu_filter`。
- 策略输出话题：`/ackermann_cmd`。
- CameraInfo 默认话题：`/rgb/camera_info`。

控制器能力不作为 ROS 参数或普通话题发布。上层 Race/Sim/Lab 模型和 TF
继续由 ROS 侧配置，两者不会互相覆盖。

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
- `docs/real_car_measurements.json` 只在换件、新车型或重新安装传感器时生成。
- Isaac Lab 训练、TensorRT 构建和 ROS 2 节点运行仍须在对应 GPU/Jetson
  环境验证；macOS 静态检查不能替代硬件验收。

当前上层模型已经使用确认值：`0.285 m` 轴距、`0.215 m` 轮距和
`0.0425 m` 有效轮半径；只有车辆、轮胎或机械结构变化时才重新标定。
