# OSRacer Lab

`osracer_lab` contains OSRacer Isaac Lab training, Sim2Sim, Sim2Real, policy
runtime, and Jetson measurement utilities.

## Repository Boundaries

| Layer | Repository | Responsibility |
| --- | --- | --- |
| Firmware | [`osrbot/osrcore`](https://github.com/osrbot/osrcore) | ESP32 control, controller capabilities, protocol |
| Chassis | [`osrbot/osracer_base`](https://github.com/osrbot/osracer_base) | ROS 2 chassis driver and runtime capability adapter |
| ROS integration | [`osrbot/osracer`](https://github.com/osrbot/osracer) | Bringup, upper vehicle model, TF, SLAM, navigation, simulation |
| Advanced development | [`osrbot/osracer_lab`](https://github.com/osrbot/osracer_lab) | Isaac, policies, Jetson, Sim2Real |

Firmware source and the Base chassis driver are not duplicated here. The public
firmware boundary contains only protocol, command units, and the anonymous
vehicle capability schema; private implementation, profile lists, capability
values, and product-control constants stay outside this repo.

The approved vehicle specification is the physical source of truth. Values
repeated below for ROS or simulation are checked runtime projections, not
independent alternatives.

The maintained dependency chain is one-way:

1. `osrcore/main` owns firmware configuration, Proto 1.1, and controller
   capabilities.
2. `osracer_base/main` owns the sanitized host contract and ROS chassis driver;
   it reads vehicle capabilities for every connection.
3. `osracer/main` pins an exact Base commit and owns bringup, the upper
   Description/Race/Sim model, and TF.
4. `osracer_lab/main` consumes those public interfaces and validates its
   simulation/runtime model against all three upstream repositories.

## Layout

```text
source/osracer_lab_assets/      Robot assets and shared hardware parameters
source/osracer_lab_tasks/       Isaac Lab tasks and MDP components
source/osracer_lab_rl/          RSL-RL integration
ros/osracer_lab_runtime/        ROS 2 policy inference and observation recorder
scripts/jetson/                 Jetson environment, sensor, and measurement tools
scripts/policy/                 Replay, TensorRT, benchmark, deployment verification
scripts/                        Training, export, contracts, calibration, Sim2Real
docs/                           Bilingual VitePress documentation
```

## Install

```bash
mkdir -p ~/osracer_ws
cd ~/osracer_ws
git clone https://github.com/osrbot/osracer_lab.git

cd ~/rlgpu_ws/IsaacLab
./isaaclab.sh -p -m pip install -e ~/osracer_ws/osracer_lab/source/osracer_lab_assets
./isaaclab.sh -p -m pip install -e ~/osracer_ws/osracer_lab/source/osracer_lab_tasks
./isaaclab.sh -p -m pip install -e ~/osracer_ws/osracer_lab/source/osracer_lab_rl
```

Build the optional 14-value state-policy ROS 2 runtime in a ROS workspace:

```bash
cd ~/osracer_ws
colcon build --symlink-install --packages-select osracer_lab_runtime
source install/setup.bash
```

## Training

```bash
~/rlgpu_ws/IsaacLab/isaaclab.sh -p scripts/train_osracer_drift.py \
  --headless --num_envs 2048 --max_iterations 2000
```

Available tasks:

- `Isaac-OSRacerDriftRL-v0`
- `Isaac-OSRacerVisualRL-v0`

Export a deployment candidate:

```bash
~/rlgpu_ws/IsaacLab/isaaclab.sh -p scripts/export_osracer_policy.py \
  --headless \
  --task Isaac-OSRacerVisualRL-v0 \
  --checkpoint logs/rsl_rl/osracer_visual/<run>/model_1999.pt
```

## Runtime Contract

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

## Documentation

- Site: <https://osrbot.github.io/osracer_lab/>
- Chinese: [`docs/index.md`](docs/index.md)
- English: [`docs/en/index.md`](docs/en/index.md)

```bash
npm ci
npm run docs:build
```

The included runtime does not implement the visual policy's camera tensor
preprocessing. Installation-specific extrinsics, camera calibration, timing,
and a matching visual preprocessor remain required before a policy is treated
as calibrated for closed-loop Sim2Real.
