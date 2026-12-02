# Firmware ESP32 dan micro-ROS

Firmware prototipe tersedia di [`firmware/esp32/esp32_robot.ino`](../firmware/esp32/esp32_robot.ino). Ia menghubungkan rencana hardware dengan topic ROS 2 yang sudah dikenal dari simulasi.

## Fungsi firmware

- Menerima `geometry_msgs/msg/Twist` dari `/cmd_vel` lewat micro-ROS UDP/Wi-Fi.
- Mengubah kecepatan linear dan angular menjadi perintah open-loop untuk motor sisi kiri dan kanan.
- Mengendalikan empat kanal motor melalui PWM dan pin arah L298N; tidak ada PID RPM karena tidak ada encoder.
- Membaca data percepatan/gyro dari IMU MPU6050-register-compatible dan menerbitkan `/imu/data`.
- Memperkirakan roll/pitch dengan complementary filter sederhana dan yaw dengan integrasi gyro. Yaw tetap drift dan tidak menjadi posisi absolut.
- Membaca satu ultrasonic dan menerbitkan `/ultrasonic/range`.
- Menghentikan gerak maju jika range dekat atau datanya kedaluwarsa, dan menghentikan semua motor jika `/cmd_vel` timeout 500 ms.

## Konfigurasi awal

Pin GPIO hanyalah contoh. Lihat tabel pin dan wiring di [`firmware/esp32/README.md`](../firmware/esp32/README.md). Salin `secrets.h.example` ke `secrets.h` untuk memasukkan kredensial Wi-Fi dan IP komputer agent; file kredensial jangan diunggah ke repositori.

Kompilasi belum diverifikasi pada board karena model ESP32 dan versi `micro_ros_arduino` belum dipilih. Kode mengasumsikan Arduino-ESP32 core 3.x dan IMU dengan WHO_AM_I `0x68`.

## Menjalankan komunikasi

Jalankan agent pada komputer ROS 2:

```bash
ros2 run micro_ros_agent micro_ros_agent udp4 --port 8888
```

Lalu kirim perintah ke robot:

```bash
ros2 topic pub /cmd_vel geometry_msgs/msg/Twist \
  "{linear: {x: 0.15}, angular: {z: 0.0}}" -r 10
```

Perintah berhenti ketika publisher berhenti dan timeout 500 ms tercapai. Uji dengan roda terangkat sebelum menjalankan robot di lantai. Perlindungan ultrasonic hanya mengawasi arah depan; firmware ini belum setara dengan sistem keselamatan perangkat keras final.
