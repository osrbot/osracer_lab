"""Action configuration for OSRacer tasks."""

from isaaclab.utils import configclass
from osracer_lab_assets.hardware_params import OSRACER_CHASSIS
from osracer_lab_tasks.mdp.actions import RCCarRWDActionCfg


@configclass
class OSRacerAckermannActionCfg:
    """RWD Ackermann action for OSRacer.

    Actions: [target_speed_mps, target_steering_rad] — aligns with real-robot deployment.
    """

    throttle_steer = RCCarRWDActionCfg(
        wheel_joint_names=[
            "left_rear_wheel_joint",
            "right_rear_wheel_joint",
        ],
        steering_joint_names=[
            "left_steering_hinge_joint",
            "right_steering_hinge_joint",
        ],
        base_length=OSRACER_CHASSIS["wheelbase_m"],
        base_width=OSRACER_CHASSIS["track_width_m"],
        wheel_radius=OSRACER_CHASSIS["wheel_radius_m"],
        scale=(3.0, 0.488),  # (MAX_SPEED m/s, max_steer_rad) — set in env __post_init__
        no_reverse=True,
        bounding_strategy="clip",
        asset_name="robot",
    )
