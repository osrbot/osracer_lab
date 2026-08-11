# OSRacer 实车参数填写表

更新日期：2026-08-11

本表用于 calibrated Sim2Sim、Sim2Real 和 Jetson 回归，也用于换件或新车型时的
参数变更记录。当前车型的底盘参数已经确定，不需要为了迁移再次测量。

## 填写规则

- 固件速度/里程计算参数以 `osrcore/main` 对应 profile 为准。
- ROS 轴距、轮距和运行限幅按 Base/OSRacer 当前车型配置维护。
- 策略动作限幅可以低于车辆参数，但不能反向改写车辆物理参数。
- “设备标称”来自器件资料，必须与实际安装、驱动配置和标定结果区分。
- 只有发生硬件变更、新增车型或安装标定时，才需要填写新的单位、方法、日期和证据路径。
- 参数回写 Base、ROS 模型或 Lab 前必须单独评审，不能通过填写本表自动生效。

## 来源

| 项 | 来源 |
|---|---|
| 固件行为 | `osrbot/osrcore` `main` |
| 底盘驱动与车型参数 | `osrbot/osracer_base` `main` |
| ROS 上位机 | `osrbot/osracer` `main` |
| 仿真和策略 | `osrbot/osracer_lab` |
| 机器可读模板 | `docs/real_car_measurements.template.json` |

## 当前确定参数

### 底盘、ROS 与仿真

| 参数 | 当前值 | 来源 | 状态 |
|---|---:|---|---|
| 轴距 | `0.285 m` | Base `red.yaml` | 当前车型值 |
| Base 速度上限 | `4.64 m/s` | Base `red.yaml` | 软件上限，不是首次测试速度 |
| Base 转向限幅 | `0.5235987756 rad` | Base `red.yaml` | 当前 ROS 限幅 |
| Red 轮半径 | `0.0425 m` | `osrcore` Red profile | 固件权威值 |
| ROS Description/Race/Sim 轮距 | `0.215 m` | `osracer_description` / `osracer_race` / `osracer_sim` | 当前车型值 |
| Lab 轮距 | `0.215 m` | `hardware_params.py` / URDF / action config | 已对齐 |
| Lab 有效轮半径 | `0.0425 m` | `hardware_params.py` / URDF / action config | 已对齐 |
| Lab 仿真最大速度 | `3.0 m/s` | `hardware_params.py` | 训练动作范围 |
| Lab 仿真最大转向 | `0.488 rad` | `hardware_params.py` | 训练动作范围 |
| 初始实车策略限速 | `0.3 m/s` | `hardware_params.py` | 首轮保守部署值 |

`0.215 m / 0.0425 m` 是当前车型基准，不需要再次测量后决定。

### ROS Race 参考参数

| 参数 | 当前值 | 状态 |
|---|---:|---|
| 质量 | `3.2 kg` | 当前整车模型值 |
| 差速器 / 主传动 | `40T/13T`、`48T/14T` | 当前机械配置 |
| 总减速比 | `10.55:1` | 与 `osrcore` Red profile 一致 |
| 电机空载转速 | `11000 RPM` | 当前电机参数 |
| 编码器 | `1024` 线、单倍频 | 与 `osrcore` Red profile PPR 一致 |
| 理论空载最高速度 | `4.64 m/s` | 当前 ROS 模型计算值 |
| 最小转弯半径 | `0.50 m` | 当前 Ackermann 模型值 |

### 运行接口

| 参数 | 当前值 |
|---|---|
| ROS / 系统 | ROS 2 Humble，JetPack 6.x / Ubuntu 22.04 |
| 串口 | `/dev/osrbot_base @ 460800` |
| 控制命令 | `v <speed_mps> <steering_deg>` |
| 默认遥测 | `stream sync` |
| 固件版本查询超时 | `0.3 s` |
| Ackermann / Twist | `/ackermann_cmd`，`/cmd_vel` |
| Odom / IMU | `/odometry/filtered`，`/imu_filter` |
| 电池显示 | 固件上报电压；Base 将 `10.8-12.6 V` 映射为 `0-100%` |

### 公开固件契约

| 参数 | 当前值 |
|---|---|
| 契约 schema / 协议 | `1 / 1.1` |
| 控制单位 | `m/s`，`deg` |
| Profile | `blue / neo / red`，均为 `profile_schema=1` |

私有固件源码、引脚、硬件标识、NVS、控制增益、标定和硬限制不在本表预填。

### 设备标称参数

| 设备 | 标称信息 | 尚需确认 |
|---|---|---|
| 相机 | DCXG200 / AR0234、全局快门、`1920 x 1200`、`90/120 fps`、`2.7 mm` 镜头 | 实际 CameraInfo、畸变、曝光、部署分辨率和帧率 |
| 激光雷达 | `270 deg`、`25 m` 级、`0.1/0.25 deg`、`10/20/25/30 Hz` | 实际型号、运行档位、topic、frame、方向和时间戳 |

### 当前外参候选冲突

| 变换 | URDF `xyz rpy` | Static TF `xyz rpy` |
|---|---|---|
| `base_link -> camera_link` | `0.12323 -0.017229 -0.053395 -1.5708 0 -1.5708` | `0.30 0 0.075 0 0 0` |
| `base_link -> laser` | `-0.082558 -0.017229 0.034095 0 0 0` | `0.10 0 0.13 0 0 0` |
| `base_link -> imu_link` | `0.0417958953212156 -0.0177578126845364 -0.063598843109235 0 0 0` | `0.22 0 0.03 0 0 0` |

这两组都只能作为待核对候选；不得在没有测量证据时任选一组作为正式外参。

## 换件、新车型或安装标定时填写

### 单车运行和换件记录

| 参数 | 填写值 | 方法 / 证据 |
|---|---|---|
| 前轴 / 后轴重量 |  |  |
| 轮胎、齿轮、电机或编码器换件信息 |  |  |
| 地面材质与打滑说明 |  |  |
| 最高速度 / 最低稳定速度 |  |  |
| 加速 / 制动响应延迟 |  |  |

### 转向与里程计

| 参数 | 填写值 | 方法 / 证据 |
|---|---|---|
| 转向零点 / 死区 / 响应时间 |  |  |
| 有效每轮 tick / 里程计比例 |  |  |
| 直线与转弯里程计误差 |  |  |

### 传感器与标定

| 参数 | 填写值 | 方法 / 证据 |
|---|---|---|
| IMU 型号、频率、量程、滤波和坐标系 |  |  |
| 相机 `fx fy cx cy`、畸变和重投影误差 |  |  |
| 相机实际分辨率、fps、曝光和时间戳来源 |  |  |
| 雷达型号、扫描方向、角分辨率、频率和时间戳 |  |  |
| `base_link -> camera_link` `xyz + rpy` |  |  |
| `base_link -> laser` `xyz + rpy` |  |  |
| `base_link -> imu_link` `xyz + rpy` |  |  |
| 串口平均 / p95 延迟 |  |  |
| 传感器时间戳来源和时钟同步 |  |  |

## 最小验收顺序

1. Lab 模型对齐当前车型的 `0.215 m / 0.0425 m`，不再把旧值作为候选。
2. 完成 CameraInfo、雷达运行参数与三传感器外参。
3. 只有换件、新车型或重新安装传感器时，才生成新的 measurement 记录。
4. 参数变更通过 calibration review 后再回写对应权威仓库。
