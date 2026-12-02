#!/usr/bin/env python3
"""WASD teleoperation with a forward ultrasonic stop interlock for Gazebo Sim."""

import curses
import math
import threading
import time

from gz.msgs10.laserscan_pb2 import LaserScan
from gz.msgs10.twist_pb2 import Twist
from gz.transport13 import Node

LINEAR_SPEED = 0.25
ANGULAR_SPEED = 0.8
STOP_DISTANCE = 0.55
SENSOR_TIMEOUT = 1.0


class SafeTeleop:
    def __init__(self):
        self.lock = threading.Lock()
        self.distance = math.inf
        self.last_sensor_time = 0.0
        self.node = Node()
        self.publisher = self.node.advertise('/safe_cmd_vel', Twist)
        self.node.subscribe(LaserScan, '/ultrasonic/range', self.on_range)

    def on_range(self, scan):
        values = [value for value in scan.ranges if math.isfinite(value)]
        with self.lock:
            self.distance = min(values, default=math.inf)
            self.last_sensor_time = time.monotonic()

    def command(self, linear, angular):
        with self.lock:
            sensor_ok = time.monotonic() - self.last_sensor_time <= SENSOR_TIMEOUT
            distance = self.distance
        blocked = linear > 0.0 and (not sensor_ok or distance <= STOP_DISTANCE)
        message = Twist()
        message.linear.x = 0.0 if blocked else linear
        message.angular.z = angular
        self.publisher.publish(message)
        return blocked, distance, sensor_ok


def teleop(screen):
    safe_teleop = SafeTeleop()
    curses.curs_set(0)
    screen.nodelay(True)
    screen.addstr(0, 0, 'Gazebo WASD teleop + ultrasonic safety')
    screen.addstr(2, 0, 'W/S: maju/mundur | A/D: belok | Spasi/X: berhenti | Q: keluar')
    screen.addstr(4, 0, f'Berhenti otomatis jika jarak depan <= {STOP_DISTANCE:.2f} m.')
    linear = angular = 0.0
    last_publish = 0.0
    running = True
    while running:
        key = screen.getch()
        if key != -1:
            char = chr(key).lower() if 0 <= key < 256 else ''
            if char == 'w':
                linear, angular = LINEAR_SPEED, 0.0
            elif char == 's':
                linear, angular = -LINEAR_SPEED, 0.0
            elif char == 'a':
                linear, angular = 0.0, ANGULAR_SPEED
            elif char == 'd':
                linear, angular = 0.0, -ANGULAR_SPEED
            elif char in ('x', ' '):
                linear = angular = 0.0
            elif char == 'q':
                linear = angular = 0.0
                running = False
            screen.refresh()
            last_publish = 0.0

        if time.monotonic() - last_publish >= 0.1:
            blocked, distance, sensor_ok = safe_teleop.command(linear, angular)
            state = 'STOP: obstacle' if blocked and sensor_ok else ('STOP: no sensor data' if blocked else 'clear')
            range_text = f'{distance:.2f} m' if sensor_ok and math.isfinite(distance) else 'no reading'
            screen.addstr(6, 0, f'{state} | range={range_text} | v={linear:+.2f} w={angular:+.2f}       ')
            screen.refresh()
            last_publish = time.monotonic()
        time.sleep(0.01)

    safe_teleop.command(0.0, 0.0)


if __name__ == '__main__':
    curses.wrapper(teleop)
