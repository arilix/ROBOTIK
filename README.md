# Even Robot

Workspace ROS 2 Humble untuk simulasi robot mobile 4 roda dengan ESP32, L298N, IMU MPU, dan satu sensor ultrasonic depan. Tahap saat ini berfokus pada model robot di Gazebo Sim, world labirin, visualisasi URDF di RViz2, teleop WASD, dan interlock ultrasonic.

## Mulai cepat

Build workspace:

```bash
source /opt/ros/humble/setup.bash
cd ~/even-robot
colcon build --symlink-install
source install/setup.bash
```

Jalankan Gazebo Sim:

```bash
ros2 launch even_robot_description simulation.launch.py
```

Jalankan kendali keyboard di terminal kedua:

```bash
source /opt/ros/humble/setup.bash
source ~/even-robot/install/setup.bash
ros2 run even_robot_description teleop_wasd.py
```

Tekan `W/S` untuk maju/mundur, `A/D` untuk belok, `Space` atau `X` untuk berhenti, dan `Q` untuk keluar. Perintah terus aktif sampai tombol lain ditekan. Gerak maju diblokir saat sensor depan membaca jarak 0,55 m atau kurang, atau ketika data sensor hilang/kedaluwarsa.

Untuk menampilkan model URDF di RViz2, jalankan di terminal lain:

```bash
source /opt/ros/humble/setup.bash
source ~/even-robot/install/setup.bash
ros2 launch even_robot_description rviz.launch.py
```

## Peran komponen

- **ESP32 + L298N:** rancangan hardware menggunakan sinyal arah dan PWM untuk motor DC. Belum ada PID kecepatan motor karena belum direncanakan encoder roda.
- **IMU MPU:** untuk membaca rotasi dan orientasi, terutama yaw. IMU tidak memberi posisi X/Y absolut; integrasi percepatan akan mengalami drift.
- **Ultrasonic:** satu sensor menghadap ke depan. Interlock simulasi menghentikan perintah maju saat obstacle dekat; sisi dan belakang tidak terawasi sensor ini.
- **Odometri Gazebo:** memberi posisi simulasi dari model roda. Ini bukan posisi hasil perhitungan IMU dan belum tersedia sebagai odometri hardware.

## Topic Gazebo

```bash
gz topic -e -t /imu/data
gz topic -e -t /ultrasonic/range
gz topic -e -t /model/even_robot/odometry
```

Pada odometri, posisi ada di `pose.position.x` dan `pose.position.y`.

## Dokumentasi

- [Modul pembelajaran robot mobile (PDF)](doc/modul-robot-mobile.pdf)
- [Modul pembelajaran robot mobile (DOCX)](doc/modul-robot-mobile.docx)
- [Persyaratan sistem](doc/persyaratan-sistem.md)
- [Wiring ESP32 dan komponen](doc/wiring-esp32-l298n.md)
- [Pengenalan dan materi dasar](doc/pengenalan-dan-materi-dasar.md)
- [Pemilihan koneksi Wi-Fi atau BLE](doc/koneksi-wireless.md)
- [Firmware ESP32 dan micro-ROS](doc/firmware-esp32.md)
- [Arsitektur robot](doc/arsitektur-robot.md)
- [L298N dan kendali motor tanpa PID kecepatan](doc/l298n-dan-kendali-motor.md)
- [Pemanfaatan IMU dan ultrasonic](doc/imu-dan-ultrasonic.md)
- [Panduan simulasi dan hasil pengujian interlock](doc/panduan-simulasi.md)

## Batasan versi sekarang

Gazebo menggunakan aktuasi differential-drive ideal; PWM, drop tegangan L298N, dan dinamika motor belum dimodelkan. Sensor dan odometri masih berada di Gazebo Transport karena bridge `ros_gz` belum tersedia di lingkungan ini. RViz2 menampilkan model/TF URDF, belum mengikuti pose Gazebo secara live. Sketch ESP32 tersedia sebagai prototipe, tetapi belum diverifikasi kompilasi pada board dan versi library target.
