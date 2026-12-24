# SPDX-FileCopyrightText: 2026 Seiya Fukushima
# SPDX-License-Identifier: MIT

"""Demo node that publishes sector crossings with random jitter."""

import random

import rclpy
from rclpy.node import Node
from std_msgs.msg import UInt8


class DemoSectorPublisher(Node):
    """Publish sector crossings of an imaginary track."""

    def __init__(self):
        super().__init__('demo_sector_publisher')
        self.declare_parameter('sector_times', [3.0, 3.2, 2.8])
        self.declare_parameter('jitter', 0.3)
        self._times = list(self.get_parameter('sector_times').value)
        self._jitter = self.get_parameter('jitter').value

        self._pub = self.create_publisher(UInt8, 'sector', 10)
        self._sector = len(self._times)
        self._timer = self.create_timer(1.0, self._tick)

    def _tick(self):
        self._pub.publish(UInt8(data=self._sector))
        nxt = self._sector % len(self._times) + 1
        wait = self._times[nxt - 1] + random.uniform(-self._jitter, self._jitter)
        self._sector = nxt
        self.destroy_timer(self._timer)
        self._timer = self.create_timer(max(wait, 0.1), self._tick)


def main():
    rclpy.init()
    node = DemoSectorPublisher()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()
