#!/usr/bin/env python3
"""Reports how much free floor space the warehouse map has (for the sales team)."""
import rclpy
from rclpy.node import Node
from nav_msgs.msg import OccupancyGrid
from std_msgs.msg import Float64


class FreeSpaceReporter(Node):

    def __init__(self):
        super().__init__('free_space_reporter')
        self.area = None
        self.create_subscription(OccupancyGrid, '/map', self.on_map, 10)
        self.pub = self.create_publisher(Float64, '/warehouse/free_area', 10)
        self.create_timer(2.0, self.report)
        self.get_logger().info('Free space reporter started')

    def on_map(self, m):
        res = m.info.resolution
        free = sum(1 for v in m.data if v == 0)
        self.area = free * res * res
        self.get_logger().info(f'Map received: {m.info.width}x{m.info.height} cells')

    def report(self):
        if self.area is None:
            self.get_logger().info('Waiting for /map ...')
            return
        self.get_logger().info(f'Free floor space: {self.area:.1f} m^2')
        self.pub.publish(Float64(data=self.area))


def main(args=None):
    rclpy.init(args=args)
    node = FreeSpaceReporter()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == '__main__':
    main()
