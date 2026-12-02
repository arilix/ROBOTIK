# Even Robot

Robot mobile 4 roda berbasis ESP32 dan micro-ROS. Satu L298N menggerakkan empat motor DC (dua kiri, dua kanan, diparalel per sisi), satu sensor HC-SR04 di depan membaca jarak, dan laptop dengan ROS 2 Humble menjalankan program penghindar rintangan. ESP32 dan laptop terhubung lewat USB Serial 115200 baud.

Panduan acuan: *Panduan Implementasi Mobile Robot ESP32 + micro-ROS (4 Roda)*. Pin, kode, dan prosedur di repositori ini mengikutinya.

## Mulai cepat

Urutan lengkap ada di [doc/panduan-menjalankan-robot.md](doc/panduan-menjalankan-robot.md). Ringkasnya:

1. Rakit sesuai [wiring](doc/wiring-esp32-l298n.md): lepas jumper ENA/ENB, ECHO lewat pembagi 1 kΩ/2 kΩ, satukan ground.
2. Uji motor dan sensor tanpa ROS: upload `firmware/robot_test/robot_test.ino`.
3. Upload `firmware/mobile_robot_ros/mobile_robot_ros.ino` (ESP32 Dev Module, Partition Scheme Huge APP).
4. Di WSL, build dan jalankan:

```bash
source /opt/ros/humble/setup.bash
cd ~/even-robot
colcon build --packages-select ultrasonic_mobile_robot
source install/setup.bash

# terminal 1
ros2 run micro_ros_agent micro_ros_agent serial --dev /dev/ttyUSB0 -b 115200
# terminal 2 (setelah ESP32 di-reset)
ros2 run ultrasonic_mobile_robot obstacle_avoider
```

Jarak < 25 cm membuat robot mundur sambil belok kiri, jarak lebih jauh membuatnya maju, dan tanpa perintah selama 500 ms motor berhenti.

## Isi repositori

| Lokasi | Isi |
| --- | --- |
| `firmware/robot_test/` | Kode 5.2: uji empat motor dan sensor tanpa ROS |
| `firmware/mobile_robot_ros/` | Kode 6.1: firmware micro-ROS USB Serial |
| `src/ultrasonic_mobile_robot/` | Kode 7.1: node `obstacle_avoider` |
| `firmware/lanjutan/esp32_robot/` | Varian lanjutan: Wi-Fi, 2 L298N, IMU |
| `src/even_robot_description/` | Simulasi Gazebo dan URDF (lanjutan) |
| `doc/` | Modul dan dokumentasi |

## Dokumentasi

- Modul pembelajaran: [PDF](doc/modul-robot-mobile.pdf) · [DOCX](doc/modul-robot-mobile.docx)
- [Pengenalan dan materi dasar](doc/pengenalan-dan-materi-dasar.md)
- [Arsitektur robot](doc/arsitektur-robot.md)
- [Persyaratan sistem](doc/persyaratan-sistem.md)
- [Wiring ESP32, L298N, HC-SR04](doc/wiring-esp32-l298n.md)
- [L298N dan kendali motor](doc/l298n-dan-kendali-motor.md)
- [Firmware ESP32 dan micro-ROS](doc/firmware-esp32.md)
- [Panduan menjalankan robot](doc/panduan-menjalankan-robot.md)
- [Sensor ultrasonic dan IMU](doc/imu-dan-ultrasonic.md)
- [USB Serial, Wi-Fi, atau BLE](doc/koneksi-wireless.md)
- [Simulasi Gazebo (lanjutan)](doc/panduan-simulasi.md)

## Batasan

- Kendali open-loop: belum ada encoder dan belum ada IMU pada rancangan utama.
- Keputusan menghindar ada di laptop; firmware hanya punya watchdog 500 ms. Pengaman jarak lokal tersedia di varian lanjutan.
- Satu sensor depan tidak melihat samping dan belakang.
- Firmware belum dikompilasi dan diuji di board fisik oleh penyusun repositori ini. Node `obstacle_avoider` sudah diuji berjalan di ROS 2 Humble.
- Simulasi Gazebo memakai roda ideal dan topic berbeda dari robot utama.
