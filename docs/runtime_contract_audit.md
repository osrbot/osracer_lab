# 四仓运行契约核对

更新日期：2026-08-11

## 权威来源

已确认的产品规格是物理参数基准。各仓库只负责下表所列运行投影；相同数值在
不同层出现时必须通过契约检查保持一致，不能各自演化。

| 内容 | 权威仓库 |
| --- | --- |
| 固件协议、ProfileID、Schema、有效轮半径、减速比、编码器 | `osrcore/main` |
| 底盘驱动、轴距、ROS 限值、frame、电池显示映射 | `osracer_base/main` |
| 精确 Base 依赖、ROS bringup、Description/Race/Sim 公开几何与话题集成 | `osracer/main` |
| 策略、测量、仿真几何与部署准备 | `osracer_lab/main` |

## 单向依赖链

1. `osrcore/main` 维护固件 Profile、Proto 1.1、有效轮半径、齿比和编码器
   参数；私有源码和产品参数不复制到公开仓库。
2. `osracer_base/main` 维护脱敏主机契约、底盘驱动，以及轴距、ROS 速度上限、
   转角和 frame 等车型运行参数。
3. `osracer/main` 固定精确 Base commit，加载对应 Profile，并维护 bringup、
   Description/Race/Sim 的公开几何和 ROS 功能包。
4. `osracer_lab/main` 只消费前三仓公开接口；本地维护时可只读核对私有 Core，
   公开 CI 不读取或复制私有固件源码。

依赖和能力只沿上述方向传递。CI 用于验证，不跨仓复制业务代码。

## 已匹配参数

| 参数 | 当前值 |
| --- | --- |
| 串口 | `/dev/osrbot_base`，`460800` baud |
| 固件协议 | `Proto 1.1` |
| 控制命令 | `v <speed_mps> <steering_deg>` |
| Base Profile | `red` / schema `1` |
| 轴距 | `0.285 m` |
| 轮距 | `0.215 m` |
| 有效轮半径 | `0.0425 m` |
| Base 最大转角 | `0.5235987756 rad` |
| 策略最大转角 | `0.488 rad` |
| 命令 watchdog | `0.5 s` |
| 固件版本查询超时 | `0.3 s` |
| 策略输入 | `/odometry/filtered`、`/imu_filter` |
| 策略输出 | `/ackermann_cmd` |
| 相机运行配置 | `/dev/video0`，`640 x 480 @ 120 fps`，`mjpeg2rgb` |

`osracer` 的底盘 launch 加载 `osracer_base/config/vehicles/red.yaml`，不再
复制轴距、限速和转角参数。Base 将 Ackermann 弧度转成固件需要的角度。

## 已知差异

- URDF 与 static TF 的相机、雷达、IMU 外参不同。
- 标称相机视场角不能替代部署分辨率下的 CameraInfo 标定。

这些差异会阻断“已标定 Sim2Real”结论，但不会阻断代码职责迁移。

当前底盘几何不在待测清单中。Lab 的共享参数、Isaac 动作模型、MuJoCo
模型和 URDF 轮距均使用已经确认的 `0.285/0.215/0.0425 m` 基线。

## 验证命令

```bash
export OSRCORE_ROOT=/path/to/osrcore-main
export OSRACER_BASE_ROOT=/path/to/osracer_base-main
export OSRACER_ROOT=/path/to/osracer-main

scripts/validate_osracer_lab.sh source-authority
scripts/validate_osracer_lab.sh source-authority-snapshot
scripts/validate_osracer_lab.sh runtime-contract
scripts/validate_osracer_lab.sh policy-observation-contract \
  --task Isaac-OSRacerVisualRL-v0
```
