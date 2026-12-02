# Persyaratan Sistem

Daftar perangkat lunak dan hardware untuk menjalankan simulasi dan menyiapkan prototipe robot. Bagian hardware masih rancangan awal, jadi pin dan kompatibilitas komponen harus dicek pada unit yang Anda pakai.

## 1. Komputer untuk simulasi

### Hardware

| Bagian | Minimum praktis | Disarankan |
| --- | --- | --- |
| Prosesor | CPU 64-bit, 4 thread | 4 core atau lebih |
| Memori | 8 GB RAM | 16 GB bila Gazebo, RViz2, dan editor dibuka bersamaan |
| Penyimpanan | 5 GB kosong | 10 GB atau lebih |
| Grafis | OpenGL yang didukung driver | GPU dengan OpenGL 3.3+ |
| Jaringan | Koneksi lokal | Wi-Fi/LAN stabil yang mengizinkan UDP antarperangkat |

Angka ini perkiraan awal, bukan hasil benchmark atau syarat resmi Gazebo/ROS 2. Beban naik bila model, sensor, atau world makin kompleks.

### Software

- Ubuntu 22.04 64-bit.
- ROS 2 Humble dan `colcon`.
- Paket ROS 2: `xacro`, `robot_state_publisher`, `joint_state_publisher_gui`, `rviz2`, `launch`, `launch_ros`.
- Gazebo Sim. Workspace dikembangkan pada versi 8.15.0, dan versi plugin harus cocok dengan Gazebo yang terpasang.
- Python 3 dengan binding Gazebo Transport (`gz.transport13` dan `gz.msgs10`) untuk teleop WASD.
- `micro_ros_agent` di komputer host bila firmware dipakai.

## 2. Toolchain firmware

- Board ESP32 dengan Wi-Fi, I²C, GPIO, dan PWM LEDC. Firmware memakai API Arduino-ESP32 core 3.x.
- Arduino IDE atau toolchain Arduino yang setara.
- Library `micro_ros_arduino` untuk board ESP32 yang menyertakan `geometry_msgs` dan `sensor_msgs`.
- micro-ROS Agent UDP di komputer, dengan port sama seperti `AGENT_PORT` di `firmware/esp32/secrets.h`.
- File `secrets.h` lokal berisi SSID, password, dan IP agent. Jangan di-commit.

Kompilasi belum diverifikasi pada board dan versi library tertentu. Lihat [panduan firmware](firmware-esp32.md).

## 3. Komponen robot

| Komponen | Jumlah | Catatan |
| --- | --- | --- |
| ESP32 | 1 | Pin map hanya contoh. Cek pin strapping, pin flash, dan pin input-only. |
| L298N | 2 | Satu kanal per motor. Arus stall motor harus masih dalam batas driver dan pendinginannya. |
| Motor DC + gearbox + roda | 4 | Tegangan dan arus cocok dengan driver dan baterai. Belum ada encoder. |
| IMU MPU | 1 | Firmware mengasumsikan register MPU6050, alamat `0x68`, WHO_AM_I `0x68`. Cocokkan dengan chip sebenarnya. |
| Ultrasonic | 1 | Kelas HC-SR04 menghadap depan. ECHO 5 V harus diturunkan ke 3,3 V. |
| Baterai motor | 1 | Tentukan dari tegangan dan arus stall motor. |
| Kabel, regulator, pembagi tegangan | secukupnya | Ground bersama wajib. Cek tegangan modul IMU. |

Karena belum ada encoder, PWM motor bersifat open-loop dan tidak ada umpan balik RPM. IMU membantu membaca rotasi, tetapi tidak memberi posisi X/Y absolut.

## 4. Jaringan untuk micro-ROS

- ESP32 dan komputer agent berada di jaringan yang bisa saling menjangkau.
- UDP port `8888` terbuka, sesuai konfigurasi firmware dan agent.
- Hindari Wi-Fi guest atau access point dengan client isolation.
- IP komputer agent harus tetap, atau `secrets.h` diperbarui bila berubah.
- Jalankan agent sebelum mengirim perintah. Firmware berhenti bila tidak ada `/cmd_vel` selama 500 ms.

## 5. Status environment saat ini

Workspace dibuat dan Gazebo/RViz2 dijalankan pada Linux x86_64 dengan ROS 2 Humble dan Gazebo Sim 8.15.0. Yang belum:

- Firmware belum diupload ke ESP32 fisik.
- Tipe board, L298N, IMU, dan ultrasonic belum ditentukan.
- `ros_gz` belum terpasang, jadi topic sensor dan odometri masih di Gazebo Transport.
- RViz2 belum mengikuti posisi robot di Gazebo.
- Kebutuhan daya dan performa akhir baru bisa ditentukan setelah motor, baterai, dan chassis dipilih.
