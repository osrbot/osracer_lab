# OSRacer 实车测量清单

本清单用于换件、新车型和传感器重新安装后的标定记录。当前车型参数已经确定，
不要求为本轮迁移重新测量；新增记录仍应保留原始数据、照片、日志和日期。

## 当前车型基线

| 项 | 当前值 | 来源 |
|---|---|---|
| 轴距 | `0.285 m` | Base `red.yaml` / Lab action config |
| Base 速度上限 | `4.64 m/s` | Base `red.yaml` 软件 Profile |
| ROS Description/Race/Sim 轮距 / 轮半径 | `0.215 / 0.0425 m` | 当前车型值；轮半径与 `osrcore` Red 一致 |
| Lab 轮距 / 有效轮半径 | `0.215 / 0.0425 m` | 共享参数、动作模型和 URDF 已对齐 |
| 仿真最大转向 | `0.488 rad` | Isaac Lab action envelope |
| ROS 转向限幅 | `0.5235987756 rad` | Base `red.yaml` |
| 串口 | `/dev/osrbot_base @ 460800` | Base driver / `osracer` launch |
| 初始实车限速 | `0.3 m/s` | sim2real 安全策略 |

`0.215 / 0.0425 m` 是当前基准，不需要再次测量后选择参数。

## 推荐采集流程

1. 在 Jetson 上停止占用底盘串口的节点。
2. 采集 Jetson 环境、串口延迟、CameraInfo 和传感器 topic。
3. 用 `scripts/create_measurement_pack.py` 生成字段包。
4. 把实测值写入 `docs/real_car_measurements.json`。
5. 运行校验和 gap report。

示例：

```bash
cd ~/osracer_ws/osracer_lab
python3 scripts/create_measurement_pack.py \
  --template docs/real_car_measurements.template.json \
  --output-dir /tmp/osracer_real_measurement_pack
```

校验：

```bash
MEASUREMENTS_FILE=docs/real_car_measurements.json \
  scripts/validate_osracer_lab.sh real-measurements

MEASUREMENTS_FILE=docs/real_car_measurements.json \
  scripts/validate_osracer_lab.sh sim2real-readiness
```

## 换件或安装变更后需要记录

| 类别 | 必填内容 |
|---|---|
| 单车标定 | 转向零点、里程计比例、轮胎磨损和换件信息 |
| 电机 / ESC | 最大速度、最小稳定速度、加减速延迟、刹车延迟 |
| IMU | 型号、频率、量程、坐标系、磁力计可用性 |
| 相机 | CameraInfo 内参、畸变、真实运行分辨率和帧率 |
| 雷达 | 真实扫描频率、角分辨率、时间戳来源 |
| 外参 | camera / lidar / IMU 相对 `base_link` 的 `xyz + rpy` |
| 时序 | 串口往返延迟、命令到执行延迟、传感器时间同步 |

## 最小首轮命令

Jetson 环境：

```bash
cd ~/osracer_ws/osracer_lab
scripts/jetson/jetson_environment_report.py --output /tmp/osracer_jetson_environment.json
```

串口延迟：

```bash
cd ~/osracer_ws/osracer_lab
python3 scripts/import_serial_latency_measurement.py \
  --measurements docs/real_car_measurements.json \
  --serial-latency /tmp/osracer_serial_latency.json
```

相机标定：

```bash
python3 scripts/import_camera_info_calibration.py \
  --measurements docs/real_car_measurements.json \
  --camera-info /tmp/osracer_camera_info.json
```

传感器预检查：

```bash
python3 scripts/import_sensor_preflight_measurements.py \
  --measurements docs/real_car_measurements.json \
  --sensor-summary /tmp/osracer_sensor_summary.json
```

## 更新规则

- 不要把未测量的猜测值写成已确认参数。
- 每个实测值都要记录单位、来源、时间和采集方式。
- 对视觉策略，必须先有 CameraInfo 标定再谈 sim2real。
- 对闭环实车，必须先通过 measurement、overlay、replay 和项目安全验收。
