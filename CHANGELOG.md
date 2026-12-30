# CHANGELOG

## [Unreleased]

### Fixed

- Aligned the Lab URDF's left rear wheel axis with the right so equal positive
  rear-wheel velocity targets roll both wheels forward.

### Changed

- Advanced ROS policy runtime and Jetson/Sim2Real utilities now live in this
  repository instead of `osracer`.
- Added the standalone ROS 2 package `osracer_lab_runtime` for policy inference
  and passive observation recording.
- Consolidated retained Jetson utilities under `scripts/jetson/` and retained
  policy/TensorRT utilities under `scripts/policy/`.
- Updated source authority and runtime-contract checks for the current
  `osrcore/main` + `osracer_base/main` + `osracer/main` architecture.
- Replaced static Base vehicle profiles with a sanitized runtime capability
  contract. Private profile lists, capability values, pins, hardware identity,
  storage details, control gains, and calibration remain outside Lab.
- Restricted the documentation development and preview servers to loopback by
  default; use an explicit host override only in a trusted environment.
- Removed duplicate and obsolete deployment helpers from the supported workflow.
- Removed the `wheeledlab` and `wheeledlab_tasks` runtime dependencies by
  incorporating the required MDP actions, observations, reset terms, and terrain
  utilities into `osracer_lab_tasks`.
- Updated URDF import configuration so fixed joints resolve to the effective
  `base_footprint` articulation root.
- Updated the task package dependencies for the self-contained runtime.
- `osracer_lab_tasks/common/__init__.py` now also exports `BlindObsCfg`.
- Added deployment notes for mapping trained policy actions to the OSRacer ROS 2
  `ackermann_cmd` bridge and firmware serial command format.
- Reworked the bilingual hardware inventory and real-car worksheet around the
  runtime capability chain. Base adapts to controller capabilities while
  OSRacer/Lab retain the upper algorithm and simulation model. Lab uses the
  confirmed `0.215 m` track width and `0.0425 m` effective wheel radius.
- Replaced machine-specific absolute paths with `$HOME` or the explicit
  `OSRACER_LAB_ROOT` override.
- Expanded the runtime contract check to cover the complete Core → Base →
  OSRacer → Lab parameter and protocol chain.
- Added reproducible Ubuntu 24.04 validation for fixed public Base/OSRacer
  revisions and documentation builds without reading private firmware source.
- Corrected the sensor-plan ownership: observation recording, policy replay,
  and Jetson validation are maintained in Lab rather than `osracer/main`.

## [0.1.0]

- Initial IsaacLab adapter for OSRacer.
- Drift RL task (`Isaac-OSRacerDriftRL-v0`) with stadium track, domain randomisation, curriculum.
- Visual RL task (`Isaac-OSRacerVisualRL-v0`) with procedural traversability terrain + tiled camera.
- RSL-RL training script (`scripts/train_osracer_drift.py`).
