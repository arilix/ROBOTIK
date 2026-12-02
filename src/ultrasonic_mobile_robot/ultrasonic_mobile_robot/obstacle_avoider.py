#!/usr/bin/env python3
"""
obstacle_avoider.py (Kode 7.1)
Node ROS 2: subscribe /ultrasonic_distance (std_msgs/Float32, cm),
publish /cmd_vel (geometry_msgs/Twist).

Nilai linear.x dan angular.z di sini ternormalisasi (-1..1), karena firmware
memakainya langsung untuk mixing vL = lin - ang dan vR = lin + ang.
"""

import rclpy
from rclpy.node import Node
from std_msgs.msg import Float32
from geometry_msgs.msg import Twist

JARAK_AMAN = 25.0   # cm: batas rintangan
V_MAJU = 0.4        # perintah maju (skala 0-1)
V_MUNDUR = -0.5     # perintah mundur
W_BELOK = 0.2       # komponen putar (skala 0-1, positif = ke kiri)


class ObstacleAvoider(Node):
    def __init__(self):
        super().__init__('obstacle_avoider')
        self.declare_parameter('jarak_aman_cm', JARAK_AMAN)
        self.jarak_aman = float(self.get_parameter('jarak_aman_cm').value)

        self.pub = self.create_publisher(Twist, '/cmd_vel', 10)
        self.sub = self.create_subscription(
            Float32, '/ultrasonic_distance', self._cb, 10)
        self.get_logger().info(
            f'Obstacle Avoider aktif. Threshold: {self.jarak_aman} cm')

    def _cb(self, msg: Float32):
        cmd = Twist()
        d = msg.data
        if d < 0:
            self.get_logger().warn(
                'Sensor timeout, berhenti.', throttle_duration_sec=1.0)
        elif d < self.jarak_aman:
            cmd.linear.x = V_MUNDUR
            cmd.angular.z = W_BELOK
            self.get_logger().info(
                f'Rintangan @ {d:.1f} cm - mundur+belok',
                throttle_duration_sec=0.5)
        else:
            cmd.linear.x = V_MAJU
            self.get_logger().info(
                f'Bebas @ {d:.1f} cm - maju', throttle_duration_sec=1.0)
        self.pub.publish(cmd)


def main(args=None):
    rclpy.init(args=args)
    node = ObstacleAvoider()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.pub.publish(Twist())   # perintah berhenti saat keluar
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
