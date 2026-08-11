# OSRacer 硬件参数

更新日期：2026-08-11

本文是 `osracer_lab` 当前用于 sim2sim、sim2real 和 Jetson 部署的实车参数入口。
当前底盘参数已经确定，不要求再次测量：固件参与速度和里程计算的参数以
`osrcore/main` 对应 profile 为准，ROS 几何和运行限幅由 Base/OSRacer 维护。
[实车测量清单](real_car_measurement_checklist.md) 只用于换件、新车型和传感器安装
标定；相机、雷达、IMU 外参冲突按 [外参对齐](extrinsics_alignment.md) 处理。

## 参数来源

- 固件权威来源：`https://github.com/osrbot/osrcore`，分支 `main`。
- 底盘驱动与车型参数权威来源：`https://github.com/osrbot/osracer_base`，分支 `main`。
- ROS 上位机权威来源：`https://github.com/osrbot/osracer`。
- 仿真和策略参数由本仓库维护，并通过三仓契约检查防止漂移。
- 当前固件串口接口：`v <vx_m/s> <steer_deg>`、`stream sync|legacy|off`、`s/m/r/b` 遥测。
- ROS 侧串口设备和波特率：`/dev/osrbot_base`，`460800`。

## 底盘与模型参数

当前参数按权威来源分层维护：

| 参数层 | 当前值 | 权威来源 | 状态 |
|---|---|---|---|
| Base `red` 轴距 | `0.285 m` | `osracer_base/config/vehicles/red.yaml` | 当前 ROS 车型值 |
| Base `red` 速度上限 | `4.64 m/s` | 同上 | 软件上限，不是首次测试速度 |
| Base `red` 最大转向 | `0.5235987756 rad` | 同上 | 当前 ROS 转向限幅 |
| Red 轮半径 | `0.0425 m` | `osrcore` Red profile | 固件速度/里程计算权威值 |
| ROS Description/Race/Sim 轮距 | `0.215 m` | `osracer_description`、`osracer_race`、`osracer_sim` | 当前车型几何值 |
| Lab 轮距 | `0.215 m` | `hardware_params.py` / URDF / action config | 已对齐当前车型 |
| Lab 有效轮半径 | `0.0425 m` | `hardware_params.py` / URDF / action config | 已对齐固件与 ROS |
| Lab 仿真最大速度 | `3.0 m/s` | `hardware_params.py` | 训练动作范围 |
| Lab 仿真最大转向 | `0.488 rad` | `hardware_params.py` | 训练动作范围 |
| 初始实车策略限速 | `0.3 m/s` | `hardware_params.py` | 首轮保守部署值 |

当前四仓基础链路统一使用 `0.215 m` 轮距和 `0.0425 m` 有效轮半径。
`3.0 m/s`、`0.488 rad`、`0.3 m/s` 属于策略动作范围，可以有意低于车型和
固件上限。

### ROS Race 公开参考值

以下数值是当前车型已经确定并用于算法和辨识流程的公开参数：

| 参数 | 当前参考值 |
|---|---:|
| 质量 | `3.2 kg` |
| 差速器齿数 | `40T / 13T` |
| 主传动齿数 | `48T / 14T` |
| 总减速比 | `10.55:1` |
| 电机空载转速 | `11000 RPM` |
| 编码器参考 | `1024` 线、单倍频 |
| 理论空载最高速度 | `4.64 m/s` |
| 最小转弯半径 | `0.50 m` |

轮半径、减速比和编码器 PPR 必须继续与 `osrcore` Red profile 一致。只有硬件
变更或建立新车型时，才按 [实车测量清单](real_car_measurement_checklist.md)
重新留证并更新这些值。

## 相机

用户提供的 AR0234 相机参数：

| 参数 | 当前值 |
|---|---|
| 型号 | `DCXG200` |
| 传感器 | `AR0234` |
| 快门 | Global shutter |
| 镜头 | `2.7 mm`，标称低畸变 / 无畸变 |
| 标称视场角 | `130 deg` |
| 分辨率 | `1920 x 1200` |
| 像元尺寸 | `3 um x 3 um` |
| 帧率 | `90 / 120 fps` |
| 接口 | USB2.0 UVC |
| 输出格式 | MJPG / YUY2 |
| 功耗 | 约 `2 W` |
| 供电 | `5 V` |
| 模组尺寸 | `36 mm x 36 mm` |
| 净重 | `59.9-67.5 g` |

当前 ROS 相机启动使用 `usb_cam`，设备为 `/dev/video0`，发布 `/rgb/image_raw`，`frame_id=camera_link`，运行配置为 `640 x 480 @ 120 fps`，格式转换为 `mjpeg2rgb`。

::: warning 相机视场角需要实测
根据像元尺寸估算，AR0234 传感器尺寸约为 `5.76 mm x 3.6 mm`。`2.7 mm` 针孔模型不能直接推出 `130 deg` 水平视场角，因此 `130 deg` 只能先视为镜头标称值。视觉 sim2real 必须用棋盘格或 AprilTag 标定得到 `fx`、`fy`、`cx`、`cy` 和畸变系数。
:::

## 激光雷达

用户提供的 25m 雷达参数：

| 参数 | 当前值 |
|---|---|
| 扫描方式 | 机械旋转 |
| 测距方式 | 脉冲 TOF |
| 水平视场角 | `270 deg` |
| 探测距离 | `>=25 m @ 70%` 反射率，`>=15 m @ 10%` 反射率 |
| 测量精度 | `+/-2 cm` |
| 角分辨率 | `0.1 deg / 0.25 deg` 可选 |
| 旋转频率 | `10 / 20 / 25 / 30 Hz` |
| 采样率 | `28.8 / 36 / 43.2 kHz` 可选 |
| 输出 | 距离、角度、强度、时间戳 |
| 传输 | UDP/IP 和 USB |
| 波长 | `940 nm` |
| 安全等级 | Class 1 |
| 尺寸 | `60 mm x 60 mm x 80 mm` |
| 重量 | `160 g` |
| 功耗 | `<=2 W` |
| 供电 | `9-36 V` |
| 防护等级 | IP65 |

当前 sim2sim 先用 `lidar_25m_planar_scan_cfg()` 建模为保守的 270 度平面扫描：`0.25 deg`、`10 Hz`、`25 m`、`1081` 条射线。真实雷达配置完成并记录时间戳后，再决定是否切到 `0.1 deg` 或更高转速。

## 实车运行接口

这些值来自 `osracer/main` 上位机代码和 `osrcore` 固件协议：

| 参数 | 当前值 |
|---|---|
| ROS 运行环境 | `ROS 2 Humble` on `JetPack 6.x / Ubuntu 22.04` |
| 底盘启动文件 | `osracer_bringup chassis_ackermann.launch.py` |
| 串口设备 | `/dev/osrbot_base` |
| 串口波特率 | `460800` |
| 控制协议 | `v <speed_mps> <steering_deg>` |
| 指令看门狗 | `0.5 s` |
| 固件版本查询超时 | `0.3 s` |
| 固件版本查询 | `fw version`，ROS 启动时打印 `OSRCORE ProjectVer` |
| Base `red` Profile | 轴距 `0.285 m`，速度上限 `4.64 m/s`，最大转向 `0.5235987756 rad` |
| Ackermann topic | `/ackermann_cmd` |
| Twist topic | `/cmd_vel` |
| 里程计 topic | `/odometry/filtered` |
| IMU topic | `/imu_filter` |
| 磁力计 topic | `/magnetometer_data` |
| 遥控 topic | `/rc_data` |
| IMU 串口帧 | `i qx qy qz qw ax ay az gx gy gz` |
| Odom 串口帧 | `o px py pz vx vy vz yaw` |
| 电池显示映射 | `10.8-12.6 V` 映射为 `0-100%`，只用于 ROS 显示 |

bridge 接收 `AckermannDrive.steering_angle`，单位为弧度；内部按 Base profile 的 `max_steering_angle=0.5235987756 rad` 限幅后，发送给固件时转换为角度。

电池电压值来自固件遥测；Base 的 `10.8-12.6 V` 只计算
`sensor_msgs/BatteryState.percentage`，不定义电池化学体系，也不修改固件低压保护。

## 公开固件契约

公开仓库只记录 ROS 集成所需的脱敏契约，权威文件是 Base 的
`test/fixtures/proto_1_1/firmware_contract.json`：

| 项 | 公开值 |
|---|---|
| 契约 schema | `1` |
| 协议 | `1.1` |
| 控制命令 | `v` |
| 线速度单位 | `m/s` |
| 转角单位 | `deg` |
| Profile | `blue / neo / red`，均为 `profile_schema=1` |

固件源码、引脚、硬件标识、NVS 布局、控制器增益、标定值和硬限制均不进入公开 Lab。仿真轮径等模型参数必须来自公开 ROS profile 或实车测量，不能从私有固件常量反向补录。

## 传感器外参

当前存在 URDF 和 static TF 不一致，必须在标定 sim2real 前解决：

| 变换 | URDF `xyz rpy` | Static TF `xyz rpy` |
|---|---|---|
| `base_link -> camera_link` | `0.12323 -0.017229 -0.053395 -1.5708 0 -1.5708` | `0.30 0 0.075 0 0 0` |
| `base_link -> laser` | `-0.082558 -0.017229 0.034095 0 0 0` | `0.10 0 0.13 0 0 0` |
| `base_link -> imu_link` | `0.0417958953212156 -0.0177578126845364 -0.063598843109235 0 0 0` | `0.22 0 0.03 0 0 0` |

实测安装位置或统一生成的 robot description 必须成为唯一来源，不能同时按 URDF 和 static TF 做相机、雷达、IMU 的 sim2real 标定。

## 仍需单独标定或记录

| 类别 | 仍需记录的安装或运行数据 |
|---|---|
| 单车标定 | 转向零点、里程计比例、轮胎磨损或换件记录 |
| 运行边界 | 最大/最低稳定速度、油门死区、加减速和制动响应 |
| IMU | 型号、频率、量程、磁力计、坐标系对齐 |
| 外参 | 相机、雷达、IMU 相对 `base_link` 的 `xyz + rpy` |
| 时序 | 串口延迟、传感器时间戳来源、时钟同步方式 |
| TF | 统一 camera、lidar、IMU 的 URDF 与 static TF |

## 在流程中的使用

- Isaac Lab：训练仍在 RTX 4080 SUPER 上高并发运行，参数文件作为任务更新参考。
- MuJoCo：第二仿真器必须使用同一套动作接口和硬件参数。
- Jetson：只部署 TorchScript / ONNX / TensorRT 策略，不在 Jetson 上训练。
- 实车：先做被动日志和离线 replay，再打开 `/ackermann_cmd` 闭环。

参数一致性检查：

```bash
python3 scripts/check_runtime_contract.py \
  --osracer-root /path/to/osracer \
  --osracer-base-root /path/to/osracer_base
scripts/validate_osracer_lab.sh sim-sensor-contract
```

完成传感器外参统一后，再开启 strict 检查：

```bash
python3 scripts/check_runtime_contract.py \
  --osracer-root /path/to/osracer \
  --osracer-base-root /path/to/osracer_base \
  --strict-extrinsics
```
