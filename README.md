# Even Robot

Workspace ROS 2 Humble untuk robot mobile empat roda dengan ESP32, dua L298N, IMU MPU, dan satu ultrasonic di depan. Tahap sekarang mencakup simulasi di Gazebo Sim (world labirin), visualisasi URDF di RViz2, teleop WASD dengan pengaman ultrasonic, dan firmware ESP32 prototipe.

## Mulai cepat

Build workspace:

```bash
source /opt/ros/humble/setup.bash
cd ~/even-robot
colcon build --symlink-install
source install/setup.bash
```

Jalankan Gazebo:

```bash
ros2 launch even_robot_description simulation.launch.py
```

Di terminal kedua, jalankan teleop keyboard:

```bash
source /opt/ros/humble/setup.bash
source ~/even-robot/install/setup.bash
ros2 run even_robot_description teleop_wasd.py
```

`W`/`S` maju/mundur, `A`/`D` belok, `Space` atau `X` berhenti, `Q` keluar. Perintah bertahan sampai tombol lain ditekan. Gerak maju diblokir saat jarak depan 0,55 m atau kurang, atau data sensor hilang.

Untuk melihat model di RViz2:

```bash
ros2 launch even_robot_description rviz.launch.py
```

## Peran komponen

- **ESP32 + L298N:** ESP32 memberi sinyal arah dan PWM, L298N menyalurkan daya ke motor. Belum ada PID kecepatan karena belum ada encoder.
- **IMU:** membaca rotasi dan orientasi (terutama yaw). Tidak memberi posisi X/Y, karena integrasi percepatan cepat drift.
- **Ultrasonic:** satu sensor menghadap depan. Sisi dan belakang tidak terpantau.
- **Odometri Gazebo:** posisi simulasi dari putaran roda, bukan dari IMU.

## Topic Gazebo

```bash
gz topic -e -t /imu/data
gz topic -e -t /ultrasonic/range
gz topic -e -t /model/even_robot/odometry
```

Posisi robot ada di `pose.position.x` dan `pose.position.y` pada odometri.

## Dokumentasi

Mulai dari modul lengkap, lalu baca dokumen lain sesuai kebutuhan.

- Modul pembelajaran: [PDF](doc/modul-robot-mobile.pdf) · [DOCX](doc/modul-robot-mobile.docx)
- [Pengenalan dan materi dasar](doc/pengenalan-dan-materi-dasar.md)
- [Arsitektur robot](doc/arsitektur-robot.md)
- [Persyaratan sistem](doc/persyaratan-sistem.md)
- [Panduan simulasi](doc/panduan-simulasi.md)
- [L298N dan kendali motor](doc/l298n-dan-kendali-motor.md)
- [IMU dan ultrasonic](doc/imu-dan-ultrasonic.md)
- [Wiring ESP32 dan komponen](doc/wiring-esp32-l298n.md)
- [Firmware ESP32 dan micro-ROS](doc/firmware-esp32.md)
- [Wi-Fi atau BLE](doc/koneksi-wireless.md)

## Batasan versi ini

- Gazebo memakai aktuasi differential drive ideal. PWM, tegangan jatuh L298N, dan dinamika motor belum dimodelkan.
- Sensor dan odometri masih di Gazebo Transport karena `ros_gz` belum tersedia.
- RViz2 menampilkan model dan TF, belum mengikuti posisi robot di Gazebo.
- Firmware ESP32 belum dikompilasi dan diuji pada board fisik.
