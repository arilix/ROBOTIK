# Firmware

| Folder | Isi | Transport |
| --- | --- | --- |
| `robot_test/` | Uji empat motor dan HC-SR04 tanpa ROS (Kode 5.2) | Serial Monitor |
| `mobile_robot_ros/` | Firmware micro-ROS utama (Kode 6.1) | USB Serial 115200 |
| `lanjutan/esp32_robot/` | Varian: 2 L298N, IMU, Wi-Fi UDP, pengaman jarak lokal | Wi-Fi |

Pin firmware utama dan `robot_test`: ENA 25, IN1 18, IN2 19, ENB 26, IN3 21, IN4 22, TRIG 32, ECHO 35, LED 2. Pengaturan Arduino IDE: ESP32 Dev Module, Partition Scheme Huge APP (3MB No OTA/1MB SPIFFS), library `micro_ros_arduino` v2.0.7-humble. Belum ada yang dikompilasi di board fisik oleh penyusun repositori ini.

Varian lanjutan memakai pin dan topic berbeda; jangan diupload ke robot yang dirakit untuk firmware utama tanpa menyesuaikan pin. Penjelasan lengkap: [../doc/firmware-esp32.md](../doc/firmware-esp32.md).
