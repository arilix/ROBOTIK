# Panduan Menjalankan Simulasi

## Persiapan dan build

Workspace ini menggunakan ROS 2 Humble dan Gazebo Sim.

```bash
source /opt/ros/humble/setup.bash
cd ~/even-robot
colcon build --symlink-install
source install/setup.bash
```

## Gazebo Sim

```bash
ros2 launch even_robot_description simulation.launch.py
```

World menampilkan robot di labirin berdinding statis dengan jalur berbelok. Jalankan teleop di terminal kedua:

```bash
source /opt/ros/humble/setup.bash
source ~/even-robot/install/setup.bash
ros2 run even_robot_description teleop_wasd.py
```

| Tombol | Fungsi |
| --- | --- |
| `W` | Maju; berhenti otomatis jika ultrasonic mendeteksi obstacle terlalu dekat. |
| `S` | Mundur. |
| `A` / `D` | Belok kiri / kanan. |
| `Space` / `X` | Berhenti. |
| `Q` | Keluar dan mengirim perintah berhenti. |

Perintah gerak bertahan sampai tombol lain ditekan. Interlock sensor hanya berlaku pada teleop WASD ini dan hanya untuk gerak maju.

## RViz2

Jalankan di terminal lain:

```bash
source /opt/ros/humble/setup.bash
source ~/even-robot/install/setup.bash
ros2 launch even_robot_description rviz.launch.py
```

RViz2 menampilkan model URDF, TF, dan GUI joint state. Karena `ros_gz` belum tersedia, RViz belum menerima pose/sensor live dari Gazebo. Gunakan Gazebo untuk melihat pose robot yang sedang bergerak.

## Topic Gazebo yang berguna

```bash
gz topic -l
gz topic -e -t /imu/data
gz topic -e -t /ultrasonic/range
gz topic -e -t /model/even_robot/odometry
```

## Interlock ultrasonic

Saat robot mendekati dinding, pembacaan `/ultrasonic/range` menurun. Pada jarak 0,55 m atau kurang, teleop memblokir perintah maju. Mundur dan belok tetap tersedia untuk membantu robot berpindah di lorong labirin; karena hanya satu ultrasonic depan, sisi dan belakang robot tidak terawasi.

## Batasan versi ini

- Tidak ada bridge Gazebo ke ROS; data di atas menggunakan Gazebo Transport.
- RViz2 belum menampilkan pose Gazebo secara live.
- Simulasi roda ideal dan belum memodelkan PWM atau dinamika L298N.
- Satu ray ultrasonic hanya mengawasi arah depan.
- Belum ada firmware ESP32, micro-ROS agent, atau konfigurasi pin hardware.
