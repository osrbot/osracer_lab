# 策略部署接口

## 职责边界

- `osracer` 启动底盘、传感器、SLAM 和导航。
- `osracer_base` 将 `/ackermann_cmd` 或 `/cmd_vel` 转换为固件串口命令。
- `osracer_lab_runtime` 记录 observation 或运行策略。
- `osrcore` 执行底层控制和固件侧运动安全门禁；公开文档不复制私有硬限制。

## 动作接口

策略输出：

```text
[target_speed_mps, target_steering_rad]
```

ROS 2 输出：

```text
ackermann_msgs/msg/AckermannDrive on /ackermann_cmd
```

Base 转换为：

```text
v <speed_mps> <steering_deg>
```

策略初始实车限幅为 `0.3 m/s` 和 `0.488 rad`；Base `red` Profile 的最大
转角为 `0.5235987756 rad`。

## Observation 合同

当前非视觉策略输入为 14 个值：位置、欧拉角、线速度、角速度和上一次
控制动作。运行时来源：

- `/odometry/filtered`
- `/imu_filter`
- `/ackermann_cmd`

详细顺序由 `scripts/check_policy_observation_contract.py` 校验。

## 启动

先启动基础 ROS：

```bash
ros2 launch osracer_bringup chassis_ackermann.launch.py
```

被动记录：

```bash
ros2 launch osracer_lab_runtime policy_observation_recorder.launch.py \
  output_path:=/tmp/osracer_policy_observations.csv
```

策略推理默认关闭动作输出：

```bash
ros2 launch osracer_lab_runtime policy_inference.launch.py \
  policy_path:=/path/to/policy.pt \
  enabled:=False
```

节点在 observation 缺失、过期、非有限或模型异常时发布零速度。

## 验证

```bash
scripts/validate_osracer_lab.sh runtime-contract
scripts/validate_osracer_lab.sh policy-observation-contract
python3 scripts/policy/policy_replay_summary.py /tmp/policy_replay.csv
```

本接口不替代车辆参数、传感器外参、CameraInfo 和实车安全验收。
