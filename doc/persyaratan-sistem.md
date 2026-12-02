# Persyaratan Sistem

## 1. Komputer

Lingkungan acuan: **Windows 11 + WSL 2 (Ubuntu 22.04) + ROS 2 Humble**. Linux Ubuntu 22.04 biasa juga bisa; langkah `usbipd` hanya diperlukan di Windows.

| Bagian | Minimum praktis | Disarankan |
| --- | --- | --- |
| Prosesor | CPU 64-bit, 4 thread | 4 core atau lebih |
| Memori | 8 GB | 16 GB bila simulasi Gazebo dipakai |
| Penyimpanan | 5 GB kosong | 10 GB atau lebih |
| Grafis | OpenGL yang didukung driver | Hanya perlu bila memakai Gazebo/RViz2 |

Angka ini perkiraan awal, bukan syarat resmi ROS 2 atau Gazebo.

### Software

- ROS 2 Humble Desktop (`/opt/ros/humble`) dan `colcon`.
- micro-ROS Agent (`micro-ros-agent`), dibangun dari source di `~/microros_ws`.
- `teleop_twist_keyboard` (opsional, untuk kendali manual).
- Windows: Arduino IDE atau Arduino CLI, dan `usbipd-win` (`winget install --exact dorssel.usbipd-win`).
- Library Arduino `micro_ros_arduino` v2.0.7-humble.
- Hanya untuk simulasi lanjutan: Gazebo Sim (dikembangkan pada 8.15.0), `xacro`, `robot_state_publisher`, `joint_state_publisher_gui`, `rviz2`, dan binding Python Gazebo Transport.

Verifikasi:

```powershell
wsl -d Ubuntu-22.04 -- bash -lc "ros2 --version"
wsl -d Ubuntu-22.04 -- micro-ros-agent --help
arduino-cli version
arduino-cli lib list | Select-String micro_ros
```

## 2. Arduino

- Board: ESP32 Dev Module (ESP32 Arduino Core 2.x atau 3.x).
- Partition Scheme: Huge APP (3MB No OTA/1MB SPIFFS).
- Port COM ESP32 terbaca di Device Manager (driver USB-serial CP210x/CH340 sesuai board).

Firmware belum diverifikasi kompilasi di board fisik oleh penyusun repositori. Lihat [firmware-esp32.md](firmware-esp32.md).

## 3. Komponen robot

| Komponen | Jumlah | Catatan |
| --- | --- | --- |
| ESP32 DevKit V1 | 1 | Logika 3,3 V. |
| L298N | 1 | Dual H-bridge, 2 A per kanal (batas teoretis, perhatikan panas). |
| Motor DC gearbox 3–6 V (1:48) + roda | 4 | Dua kiri, dua kanan, dipasang paralel per sisi. |
| HC-SR04 | 1 | Di depan chassis, ECHO lewat pembagi tegangan. |
| Resistor 1 kΩ dan 2 kΩ | 1 set | Pembagi ECHO. |
| Baterai Li-Ion pack (JST) | 1 | 2S atau 3S; ukur tegangannya dulu. |
| Chassis 4 roda, saklar ON/OFF, kabel jumper, kabel USB Micro-B | secukupnya | |
| Buck converter 5 V (LM2596/MP1584) | 1 | Hanya untuk mode tanpa USB. |

Tidak ada encoder dan IMU pada rancangan utama, jadi kendali motor open-loop.

## 4. Catatan lingkungan repositori

- Package `ultrasonic_mobile_robot` sudah diuji build dan berjalan di ROS 2 Humble.
- Firmware belum diupload ke ESP32 fisik oleh penyusun.
- Simulator RViz2 yang disebut di panduan acuan (`robot_simulator.py`) tidak ada di repositori ini; simulasi yang tersedia adalah Gazebo (lanjutan).
