# 实车参数

本页记录当前车型参数、公开 ROS 契约和安装标定事项。与速度和里程计算相关的
物理参数以私有 `osrcore/main` 对应 profile 为准，但不向公开仓库复制固件引脚、
控制增益、NVS 或硬安全限制。

## 已确认的软件接口

| 项 | 当前值 |
|---|---|
| 固件权威来源 | `osrbot/osrcore` `main` |
| ROS 底盘 | `osrbot/osracer_base` `main` |
| ROS 上位机 | `osrbot/osracer` `main` |
| Jetson / ROS | JetPack 6.x / Ubuntu 22.04，ROS 2 Humble |
| 串口 | `/dev/osrbot_base @ 460800` |
| 控制命令 | `v <speed_mps> <steering_deg>` |
| 启动遥测 | `stream sync` |
| 固件版本查询 | `fw version` |

## 公开固件契约

| 项 | 公开值 |
|---|---|
| 契约 schema | `1` |
| 协议 | `1.1` |
| 线速度单位 | `m/s` |
| 转角单位 | `deg` |
| Profile | `blue / neo / red`，均为 `profile_schema=1` |

固件引脚、硬件标识、NVS 布局、控制器增益、标定值和硬限制不属于公开 Lab 契约。

## 当前车型与软件参数

| 项 | 当前值 | 状态 |
|---|---:|---|
| Base `red` 轴距 | `0.285 m` | ROS 软件 Profile |
| Base `red` 速度 / 转向上限 | `4.64 m/s` / `0.5235987756 rad` | ROS 软件限幅 |
| ROS Description/Race/Sim 轮距 / 轮半径 | `0.215 m` / `0.0425 m` | 当前车型值；轮半径与 `osrcore` Red profile 一致 |
| Lab 轮距 / 有效轮半径 | `0.215 m` / `0.0425 m` | 参数、动作模型和 URDF 已对齐 |
| Lab 仿真最大转向 | `0.488 rad` | 训练动作范围 |
| 初始实车策略限速 | `0.3 m/s` | 首轮保守部署值 |

当前车型不需要重新测量轮距和轮半径来决定取值。策略动作范围可以继续低于
车型上限。

## 仍需单独标定或记录

优先填写 [实车参数填写表](real_car_parameter_fill_sheet.md)。

| 优先级 | 参数 | 用途 |
|---:|---|---|
| 1 | 单车转向零点、里程计比例和换件记录 | 每车 NVS 标定和维护 |
| 2 | 最大/最低稳定速度和加减速延迟 | 应用运行边界 |
| 3 | 相机内参 | 视觉 Sim2Real |
| 4 | 相机、雷达和 IMU 外参 | 多传感器融合 |
| 5 | 串口延迟和传感器时间戳 | 闭环与 replay |

正式模型有效轮半径使用 `osrcore` Red profile 的 `0.0425 m`。

## 外参冲突

当前 `base_link -> camera_link`、`base_link -> laser`、`base_link -> imu_link` 在 URDF 和 static TF 中不一致。标定后必须选择一个权威来源，详见 [外参对齐](extrinsics_alignment.md)。
