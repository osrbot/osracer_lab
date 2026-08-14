# 实车参数

本页记录当前车辆模型、公开 ROS 契约和安装标定事项。控制器运行能力由私有
`osrcore/main` 配置并在连接时提供给 Base，不向公开仓库复制 Profile 列表、
能力值、固件引脚、控制增益或存储细节。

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
| 车辆能力 | `vehicle get` Contract 1；固定字段和单位 |

固件引脚、硬件标识、NVS 布局、控制器增益、标定值和硬限制不属于公开 Lab 契约。

## 当前车型与软件参数

| 项 | 当前值 | 状态 |
|---|---:|---|
| ROS Race 轴距 | `0.285 m` | 上层算法模型 |
| ROS Race 理论速度 / 转向参考 | `4.64 m/s` / `0.5235987756 rad` | 上层模型值，不是控制器限值 |
| ROS Description/Race/Sim 轮距 / 轮半径 | `0.215 m` / `0.0425 m` | 当前车型模型值 |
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

正式上层模型有效轮半径为已确认的 `0.0425 m`。

## 外参冲突

当前 `base_link -> camera_link`、`base_link -> laser`、`base_link -> imu_link` 在 URDF 和 static TF 中不一致。标定后必须选择一个权威来源，详见 [外参对齐](extrinsics_alignment.md)。
