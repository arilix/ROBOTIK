# Simulasi Gazebo (Bahan Lanjutan)

Simulasi ini berdiri sendiri dan tidak memakai topic robot utama (`/ultrasonic_distance`). Sensor dan odometri berada di Gazebo Transport: `/imu/data`, `/ultrasonic/range` (meter), dan `/model/even_robot/odometry`. Untuk menjalankan robot fisik, lihat [panduan-menjalankan-robot.md](panduan-menjalankan-robot.md). Simulator RViz2 (`robot_simulator.py`) yang disebut di panduan acuan tidak termasuk di repositori ini.

## Build

Workspace ini memakai ROS 2 Humble dan Gazebo Sim.

```bash
source /opt/ros/humble/setup.bash
cd ~/even-robot
colcon build --symlink-install
source install/setup.bash
```

Setiap terminal baru harus menjalankan dua perintah `source` sebelum memakai `ros2 launch` atau `ros2 run`.

## Gazebo dan teleop

```bash
ros2 launch even_robot_description simulation.launch.py
```

World berisi robot di labirin dengan dinding statis dan beberapa tikungan. Di terminal kedua, jalankan teleop:

```bash
source /opt/ros/humble/setup.bash
source ~/even-robot/install/setup.bash
ros2 run even_robot_description teleop_wasd.py
```

| Tombol | Fungsi |
| --- | --- |
| `W` | Maju (0,25 m/s). Diblokir bila ultrasonic mendeteksi benda terlalu dekat. |
| `S` | Mundur. |
| `A` / `D` | Putar kiri / kanan (0,8 rad/s). |
| `Space` / `X` | Berhenti. |
| `Q` | Keluar dan mengirim perintah berhenti. |

Perintah bertahan sampai tombol lain ditekan, jadi tekan `X` untuk berhenti. Fokus harus berada di terminal teleop. Pengaman hanya ada di teleop ini dan hanya untuk gerak maju.

## RViz2

```bash
ros2 launch even_robot_description rviz.launch.py
```

RViz2 menampilkan model URDF, TF, dan GUI joint state. Karena `ros_gz` belum tersedia, ia belum menerima posisi atau sensor dari Gazebo. Lihat gerak robot di jendela Gazebo.

## Topic yang berguna

```bash
gz topic -l
gz topic -e -t /imu/data
gz topic -e -t /ultrasonic/range
gz topic -e -t /model/even_robot/odometry
```

## Pengaman ultrasonic

Saat robot mendekati dinding, nilai `/ultrasonic/range` mengecil. Pada 0,55 m atau kurang, teleop memblokir perintah maju. Mundur dan belok tetap boleh agar robot bisa keluar dari lorong, dan karena hanya ada satu sensor di depan, sisi dan belakang tidak terpantau.

## Batasan

- Belum ada bridge Gazebo ke ROS; data memakai Gazebo Transport.
- RViz2 belum menampilkan posisi live dari Gazebo.
- Roda simulasi ideal; PWM dan dinamika L298N belum dimodelkan.
- Satu ray ultrasonic hanya mengawasi arah depan.
- Firmware utama memakai topic berbeda dari simulasi ini, jadi keduanya tidak saling terhubung.
