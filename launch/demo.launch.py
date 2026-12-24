# SPDX-FileCopyrightText: 2026 Seiya Fukushima
# SPDX-License-Identifier: MIT

from launch import LaunchDescription
from launch_ros.actions import Node


def generate_launch_description():
    sector_delta = Node(
        package='sector_delta',
        executable='sector_delta',
        output='screen',
    )
    demo = Node(
        package='sector_delta',
        executable='demo_sector_publisher',
        parameters=[{'sector_times': [1.0, 1.1, 0.9]}],
        output='screen',
    )
    return LaunchDescription([sector_delta, demo])
