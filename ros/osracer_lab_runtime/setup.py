from glob import glob

from setuptools import find_packages, setup


package_name = "osracer_lab_runtime"

setup(
    name=package_name,
    version="0.1.0",
    packages=find_packages(exclude=["test"]),
    data_files=[
        (
            "share/ament_index/resource_index/packages",
            [f"resource/{package_name}"],
        ),
        (f"share/{package_name}", ["package.xml"]),
        (f"share/{package_name}/launch", glob("launch/*.launch.py")),
    ],
    install_requires=["setuptools"],
    zip_safe=True,
    maintainer="osrbot",
    maintainer_email="winter@osrbot.com",
    description="ROS 2 runtime bridge for OSRacer Lab policies.",
    license="MIT",
    entry_points={
        "console_scripts": [
            "policy_inference = osracer_lab_runtime.policy_inference:main",
            "policy_observation_recorder = "
            "osracer_lab_runtime.policy_observation_recorder:main",
        ],
    },
)
