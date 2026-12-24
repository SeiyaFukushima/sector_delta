# SPDX-FileCopyrightText: 2026 Seiya Fukushima
# SPDX-License-Identifier: MIT

"""ROS 2 node that publishes the delta against the theoretical best lap."""

import rclpy
from rclpy.node import Node
from std_msgs.msg import Float64, UInt8
from std_srvs.srv import Empty

from sector_delta.delta_calculator import DeltaCalculator


class SectorDeltaNode(Node):
    """Subscribe to sector crossings and publish the delta."""

    def __init__(self):
        super().__init__('sector_delta')
        self.declare_parameter('num_sectors', 3)
        num_sectors = self.get_parameter('num_sectors').value
        self._calc = DeltaCalculator(num_sectors)

        self._pub_delta = self.create_publisher(Float64, 'delta', 10)
        self._pub_best = self.create_publisher(Float64, 'theoretical_best', 10)
        self.create_subscription(UInt8, 'sector', self._on_sector, 10)
        self.create_service(Empty, 'reset', self._on_reset)

    def _on_sector(self, msg):
        t = self.get_clock().now().nanoseconds * 1e-9
        try:
            delta = self._calc.on_sector(msg.data, t)
        except ValueError as e:
            self.get_logger().warning(str(e))
            return

        if delta is not None:
            self._pub_delta.publish(Float64(data=delta))
        best = self._calc.theoretical_best
        if best is not None:
            self._pub_best.publish(Float64(data=best))
            self.get_logger().info(f'delta: {delta:+.3f} s')
            
    def _on_reset(self, request, response):
        self._calc.reset()
        self.get_logger().info('Reset sector bests')
        return response


def main():
    rclpy.init()
    node = SectorDeltaNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()
