# Firmware ESP32 dan micro-ROS

Firmware prototipe ada di [`firmware/esp32/esp32_robot.ino`](../firmware/esp32/esp32_robot.ino). Ia menghubungkan hardware dengan topic ROS 2 yang sama seperti di simulasi.

## Yang dikerjakan firmware

- Menerima `geometry_msgs/msg/Twist` dari `/cmd_vel` lewat micro-ROS UDP/Wi-Fi.
- Mengubah `linear.x` dan `angular.z` menjadi nilai motor kiri dan kanan, lalu ke PWM dan pin arah L298N. Semua open-loop karena belum ada encoder.
- Membaca IMU (register kompatibel MPU6050) setiap 10 ms dan menerbitkan `/imu/data`. Roll dan pitch diperkirakan dengan complementary filter, yaw dari integrasi gyro sehingga bisa drift.
- Membaca ultrasonic setiap 100 ms dan menerbitkan `/ultrasonic/range`.
- Menghentikan gerak maju bila jarak ≤ 0,55 m atau data jarak lebih tua dari 500 ms.
- Menghentikan semua motor bila tidak ada `/cmd_vel` selama 500 ms.

## Perhitungan motor

Dengan lebar roda `TRACK_WIDTH = 0,32 m`, batas `MAX_LINEAR = 0,35 m/s` dan `MAX_ANGULAR = 1,2 rad/s`:

```text
kiri  = (v − ω·0,16) / 0,35
kanan = (v + ω·0,16) / 0,35        (dipotong ke −1 … +1)
duty  = 55 + |nilai| × 200
```

Contoh: v = 0,2 dan ω = 1,0 memberi kiri 0,11 (duty ≈ 77) dan kanan 1,0 (duty 255).

## Konfigurasi

Pin GPIO hanya contoh. Tabel pin dan wiring ada di [`firmware/esp32/README.md`](../firmware/esp32/README.md) dan [wiring-esp32-l298n.md](wiring-esp32-l298n.md). Salin `secrets.h.example` menjadi `secrets.h`, isi SSID, password, IP komputer agent, dan port. Jangan commit `secrets.h`.

Kompilasi belum diuji pada board fisik karena model ESP32 dan versi `micro_ros_arduino` belum ditentukan. Kode mengasumsikan Arduino-ESP32 core 3.x dan IMU dengan WHO_AM_I `0x68`.

## Menjalankan

Di komputer ROS 2, jalankan agent:

```bash
ros2 run micro_ros_agent micro_ros_agent udp4 --port 8888
```

Kirim perintah uji:

```bash
ros2 topic pub /cmd_vel geometry_msgs/msg/Twist \
  "{linear: {x: 0.15}, angular: {z: 0.0}}" -r 10
```

Opsi `-r 10` mengirim perintah 10 kali per detik. Itu perlu karena perintah dianggap kedaluwarsa setelah 500 ms. Bila publisher dihentikan, motor ikut berhenti. Uji pertama selalu dengan roda terangkat. Pengaman ultrasonic hanya mengawasi arah depan dan belum setara sistem keselamatan final.
