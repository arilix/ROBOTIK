# Firmware Lanjutan: Wi-Fi, 2 L298N, IMU

> Varian lanjutan. Firmware utama robot ada di [../../mobile_robot_ros](../../mobile_robot_ros/mobile_robot_ros.ino) dan memakai wiring berbeda (1 L298N, USB Serial). Pin dan topic di bawah hanya berlaku untuk varian ini. Wiring varian ini: setiap motor satu kanal, jadi dua L298N.

Sketch Arduino untuk ESP32 dengan micro-ROS lewat Wi-Fi, dua L298N, IMU berregister MPU6050, dan satu ultrasonic trigger/echo. Penjelasan cara kerjanya ada di [doc/firmware-esp32.md](../../../doc/firmware-esp32.md).

## Asumsi

- Arduino-ESP32 core 3.x (API `ledcAttach`).
- `micro_ros_arduino` sudah terpasang dan dikonfigurasi untuk board ESP32, dengan `geometry_msgs` dan `sensor_msgs`.
- IMU kompatibel register MPU6050 di alamat I²C `0x68`. Nama "MPU 4050" di dokumen proyek perlu dicocokkan dengan tulisan pada chip. Jika WHO_AM_I bukan `0x68`, firmware berhenti saat startup, dan chip lain butuh driver sendiri.
- Dua modul L298N, satu kanal per motor.
- Perintah berupa `geometry_msgs/msg/Twist` pada `/cmd_vel`.

## Persiapan

1. Pasang board package ESP32 dan library `micro_ros_arduino`.
2. Buka `esp32_robot.ino` di Arduino IDE dan pilih board yang benar.
3. Salin `secrets.h.example` menjadi `secrets.h`, isi Wi-Fi dan IP komputer agent.
4. Upload. Saat startup, gyro dikalibrasi sekitar 1,2 detik, jadi robot harus diam.

Firmware belum pernah dikompilasi di board fisik, jadi periksa kecocokan API dan konfigurasi library sebelum upload.

## Pin map contoh

| Fungsi | GPIO |
| --- | --- |
| IMU SDA / SCL | 21 / 22 |
| Ultrasonic TRIG / ECHO | 4 / 35 |
| Motor kiri depan EN / IN1 / IN2 | 25 / 26 / 27 |
| Motor kiri belakang EN / IN1 / IN2 | 14 / 16 / 17 |
| Motor kanan depan EN / IN1 / IN2 | 32 / 33 / 18 |
| Motor kanan belakang EN / IN1 / IN2 | 19 / 23 / 13 |

Ini pin contoh. Sesuaikan dengan board Anda lewat struct motor dan konstanta di awal sketch, dan hindari pin strapping atau pin flash. Lepas jumper ENA/ENB agar enable L298N menerima PWM. Wiring lengkap ada di [doc/wiring-esp32-l298n.md](../../../doc/wiring-esp32-l298n.md). Intinya:

- satukan semua ground,
- daya motor dari baterai sendiri, bukan dari ESP32,
- ECHO 5 V diturunkan ke 3,3 V sebelum GPIO 35,
- uji arah motor dengan roda terangkat, dan ubah `invert=true` bila arahnya terbalik.

## Menjalankan

```bash
ros2 run micro_ros_agent micro_ros_agent udp4 --port 8888
ros2 topic pub /cmd_vel geometry_msgs/msg/Twist \
  "{linear: {x: 0.15}, angular: {z: 0.0}}" -r 10
```

Topic firmware:

- Subscriber `/cmd_vel`: `linear.x` dan `angular.z`.
- Publisher `/imu/data`: percepatan, kecepatan sudut, orientasi.
- Publisher `/ultrasonic/range`: `sensor_msgs/msg/Range`.

## Perilaku dan batasan

- Open-loop PWM: tidak ada encoder dan tidak ada PID kecepatan.
- Batas linear ±0,35 m/s dan angular ±1,2 rad/s. PWM minimum awal 55/255, dan perlu dikalibrasi pada chassis nyata.
- Motor berhenti setelah 500 ms tanpa perintah.
- Gerak maju diblokir bila jarak ≤ 0,55 m atau data range kedaluwarsa. Samping dan belakang tidak terlindungi.
- Roll/pitch dari complementary filter, yaw dari integrasi gyro sehingga drift. IMU tidak memberi posisi X/Y.
- Bila tidak ada echo, jarak dianggap maksimum. Sensor rusak dan tidak ada pantulan belum bisa dibedakan.
- `pulseIn` bisa menahan loop sampai 25 ms.
- Ini prototipe, bukan sistem keselamatan final.

## Urutan uji

1. Roda terangkat, tanpa beban: cek kalibrasi IMU dan koneksi agent.
2. Cek topic `/imu/data` dan `/ultrasonic/range`.
3. Uji motor satu per satu pada PWM rendah, pastikan arahnya benar.
4. Hentikan publisher `/cmd_vel` dan pastikan motor mati.
5. Uji pengaman dengan benda lunak di depan sensor.
6. Baru uji di lantai pada kecepatan rendah, dengan pemutus daya mudah dijangkau.
