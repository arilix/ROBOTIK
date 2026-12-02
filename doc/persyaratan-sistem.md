# Persyaratan Sistem

Dokumen ini mencatat perangkat lunak dan hardware yang diperlukan untuk menjalankan simulasi serta menyiapkan prototipe robot. Persyaratan hardware adalah rancangan awal; pin dan kompatibilitas komponen harus diperiksa terhadap unit yang benar-benar dipakai.

## 1. Komputer untuk simulasi

### Perangkat keras

| Bagian | Minimum praktis | Disarankan |
| --- | --- | --- |
| Prosesor | CPU 64-bit dengan 4 thread | 4 core atau lebih |
| Memori | 8 GB RAM | 16 GB RAM untuk Gazebo, RViz2, dan tool pengembangan bersamaan |
| Penyimpanan | 5 GB ruang kosong untuk workspace dan build | 10 GB atau lebih |
| Grafis | OpenGL yang didukung driver OS | GPU/driver dengan dukungan OpenGL 3.3+ untuk GUI Gazebo dan RViz2 |
| Jaringan | Koneksi lokal untuk micro-ROS | Wi-Fi/LAN stabil yang mengizinkan komunikasi UDP antarperangkat |

Nilai di atas adalah rekomendasi awal, bukan hasil benchmark atau batas minimum resmi Gazebo/ROS 2. Beban simulasi bertambah jika model, sensor, atau resolusi world ditambah.

### Perangkat lunak

- Ubuntu 22.04 64-bit.
- ROS 2 Humble.
- `colcon` untuk build workspace.
- Paket ROS 2: `xacro`, `robot_state_publisher`, `joint_state_publisher_gui`, `rviz2`, `launch`, dan `launch_ros`.
- Gazebo Sim. Workspace ini dikembangkan pada Gazebo Sim 8.15.0; versi Gazebo dan plugin harus cocok dengan sistem yang digunakan.
- Python 3 dan Gazebo Transport Python bindings yang menyediakan `gz.transport13` serta `gz.msgs10` untuk node WASD.
- Jika firmware digunakan: paket ROS 2 `micro_ros_agent` pada komputer host.

## 2. Toolchain dan konfigurasi firmware

- Board ESP32 yang menyediakan Wi-Fi, I2C, GPIO, dan PWM LEDC; firmware contoh menggunakan API Arduino-ESP32 core 3.x.
- Arduino IDE atau toolchain Arduino yang setara.
- Library `micro_ros_arduino` yang dikompilasi/dikonfigurasi untuk board ESP32 dan mencakup `geometry_msgs` serta `sensor_msgs`.
- Komputer ROS 2 yang menjalankan micro-ROS Agent UDP pada port yang sama dengan `AGENT_PORT` di `firmware/esp32/secrets.h`.
- File `secrets.h` lokal berisi SSID, password, dan alamat IP agent. Jangan commit file ini.

Kompilasi firmware belum diverifikasi terhadap board dan versi library tertentu. Lihat [panduan firmware](firmware-esp32.md) untuk asumsi dan konfigurasi yang perlu dicocokkan.

## 3. Komponen hardware robot

| Komponen | Jumlah/rancangan | Catatan kompatibilitas |
| --- | --- | --- |
| ESP32 | 1 board | Pin map di firmware hanya contoh; cek pin strapping, pin flash, dan kemampuan board. |
| L298N | 2 modul dual H-bridge | Firmware memakai satu kanal per motor. Pastikan arus stall motor masih sesuai kemampuan driver dan pendinginan. |
| Motor DC ber-gear dan roda | 4 motor | Tegangan kerja dan arus harus cocok dengan driver serta catu daya. Tidak ada encoder pada rancangan saat ini. |
| IMU MPU | 1 modul | Sketch saat ini mengasumsikan protokol/register kompatibel MPU6050 pada alamat I2C `0x68` dan WHO_AM_I `0x68`. Cocokkan chip sebenarnya. |
| Ultrasonic | 1 sensor trigger/echo | Contoh pemasangan seperti HC-SR04 menghadap ke depan. Level ECHO 5 V harus diturunkan ke 3,3 V sebelum masuk ESP32. |
| Catu daya motor | 1 sesuai motor | Tentukan berdasarkan tegangan dan arus stall motor; jangan memberi daya motor dari ESP32. |
| Kabel dan regulator sesuai kebutuhan | Secukupnya | Gunakan ground bersama; pastikan tegangan modul IMU aman untuk GPIO ESP32. |

Rancangan ini tidak memuat encoder roda. Karena itu, PWM motor bersifat open-loop dan tidak menghasilkan umpan balik RPM. IMU membantu membaca rotasi/orientasi, tetapi tidak memberi posisi X/Y absolut.

## 4. Persyaratan jaringan micro-ROS

- ESP32 dan komputer agent terhubung ke jaringan yang dapat saling menjangkau.
- UDP port `8888` terbuka sesuai konfigurasi firmware dan agent.
- Hindari Wi-Fi guest atau access point dengan client isolation.
- IP komputer agent harus stabil atau diperbarui di `secrets.h` jika berubah.
- Jalankan agent sebelum mengirim perintah; firmware berhenti jika tidak menerima `/cmd_vel` selama 500 ms.

## 5. Catatan untuk environment workspace ini

Workspace dibuat dan Gazebo/RViz2 telah dijalankan pada Linux x86_64 dengan ROS 2 Humble dan Gazebo Sim 8.15.0. Namun:

- Firmware belum di-upload atau diuji pada ESP32 fisik.
- Versi board, L298N, IMU, dan ultrasonic aktual belum ditentukan.
- `ros_gz` bridge tidak tersedia, sehingga topic sensor dan odometri simulasi berada di Gazebo Transport.
- RViz2 menampilkan model URDF, belum mengikuti pose Gazebo secara live.
- Spesifikasi performa dan kebutuhan daya akhir harus ditentukan setelah motor, baterai, dan chassis dipilih.
