# 四仓运行契约核对

更新日期：2026-08-15

## 权威来源

已确认的产品规格是物理参数基准。各仓库只维护其运行投影，重复数值必须通过
契约检查保持一致。

| 内容 | 权威仓库 |
| --- | --- |
| 固件协议、控制器能力、传感和底层控制 | `osrcore/main` |
| ROS 2 底盘驱动、公开能力合同和连接期适配 | `osracer_base/main` |
| 精确 Base 依赖、bringup、上层车辆模型、TF 和 ROS 功能 | `osracer/main` |
| 策略、测量、仿真模型和部署准备 | `osracer_lab/main` |

## 单向依赖链

1. `osrcore/main` 配置车辆能力，并通过 Proto 1.1 的 `vehicle get` Contract 1
   在运行时提供给主机。私有源码、Profile 列表和具体能力值不复制到公开仓库。
2. `osracer_base/main` 维护匿名公共合同和底盘驱动。每次连接时校验固件、
   Profile/Schema 与车辆能力，把轴距、前后速度限值、转角限值和电池显示范围
   仅绑定在当前连接的内存中。
3. `osracer/main` 固定精确 Base commit，维护 ROS bringup、Race/Sim 上层模型、
   Description、TF 和应用功能包；不再加载 Base 车型 YAML。
4. `osracer_lab/main` 消费前三仓公开接口，并维护仿真和策略所需的上层模型。

TF 不属于控制器能力合同。传感器安装位置、frame 名称和静态变换继续由 ROS
Description 与 launch 配置管理。

## 已匹配接口与上层模型

| 项 | 当前值 |
| --- | --- |
| 串口 | `/dev/osrbot_base`，`460800` baud |
| 固件协议 | Proto 1.1 |
| 控制命令 | `v <speed_mps> <steering_deg>` |
| 车辆能力 | `vehicle get` Contract 1 |
| ROS Race 轴距 | `0.285 m` |
| ROS/Lab 轮距 | `0.215 m` |
| ROS/Lab 有效轮半径 | `0.0425 m` |
| ROS Race 转向参考 | `0.5235987756 rad` |
| 策略最大转向 | `0.488 rad` |
| 命令 watchdog | `0.5 s` |
| 固件版本查询超时 | `0.3 s` |
| 策略输入 | `/odometry/filtered`、`/imu_filter` |
| 策略输出 | `/ackermann_cmd` |
| 相机运行配置 | `/dev/video0`，`640 x 480 @ 120 fps`，`mjpeg2rgb` |

Base 使用控制器报告的能力保护当前连接；Race、Sim 和 Lab 的数值用于上层算法
模型，两者职责不同。客户可以调整上层算法模型，但不能通过 ROS 参数改写控制器
能力。

## 已知差异

- URDF 与 static TF 的相机、雷达、IMU 外参不同。
- 标称相机视场角不能替代部署分辨率下的 CameraInfo 标定。

这些差异会阻断“已标定 Sim2Real”结论，但不影响底盘连接合同。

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
