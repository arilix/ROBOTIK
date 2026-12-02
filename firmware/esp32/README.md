# Firmware ESP32

Sketch Arduino untuk ESP32 dengan micro-ROS Wi-Fi, dua L298N, IMU MPU dengan register kompatibel MPU6050, dan satu sensor ultrasonic trigger/echo.

## Asumsi

- Arduino-ESP32 core 3.x (`ledcAttach` API).
- Library `micro_ros_arduino` sudah dipasang dan dikonfigurasi untuk board ESP32.
- IMU kompatibel register MPU6050, alamat I2C `0x68`.
- Dua modul L298N dipakai agar tiap motor mendapat satu kanal H-bridge.
- Perintah menggunakan `geometry_msgs/msg/Twist` pada `/cmd_vel`.

Nama “MPU 4050” perlu dicocokkan dengan tulisan/chip pada modul. Firmware akan berhenti saat startup jika WHO_AM_I bukan `0x68`; protokol chip yang berbeda perlu driver yang sesuai.

## Persiapan

1. Pasang board package ESP32 dan library `micro_ros_arduino` yang sesuai.
2. Buka `esp32_robot.ino` di Arduino IDE dan pilih board yang benar.
3. Salin `secrets.h.example` menjadi `secrets.h`, lalu isi Wi-Fi dan IP komputer micro-ROS Agent.
4. Pastikan library micro-ROS menyertakan `geometry_msgs` dan `sensor_msgs`.
5. Upload firmware. Saat startup gyro dikalibrasi sekitar 1,2 detik; robot harus diam.

Firmware ini belum dikompilasi ke board fisik karena tipe board serta versi library micro-ROS belum ditentukan. Periksa kecocokan API dan konfigurasi library sebelum upload.

## Pin map contoh

| Fungsi | GPIO |
| --- | --- |
| IMU SDA / SCL | 21 / 22 |
| Ultrasonic TRIG / ECHO | 4 / 35 |
| Motor kiri depan EN / IN1 / IN2 | 25 / 26 / 27 |
| Motor kiri belakang EN / IN1 / IN2 | 14 / 16 / 17 |
| Motor kanan depan EN / IN1 / IN2 | 32 / 33 / 18 |
| Motor kanan belakang EN / IN1 / IN2 | 19 / 23 / 13 |

Pin tersebut contoh, bukan pin wajib. Cocokkan dengan board dan ubah struct motor/konstanta di awal sketch. Hindari pin strapping/flash yang bermasalah. Lepas jumper ENA/ENB agar pin enable L298N menerima PWM.

## Wiring penting

Lihat diagram dan pemetaan kabel lengkap di [dokumen wiring ESP32/L298N](../../doc/wiring-esp32-l298n.md).

- Gunakan dua L298N, satu kanal untuk setiap motor. Pastikan arus stall motor dan panas masih sesuai rating driver.
- Satukan ground ESP32, L298N, catu motor, IMU, dan ultrasonic.
- Motor memakai catu daya motor tersendiri; jangan ambil daya motor dari pin ESP32.
- GPIO ESP32 bekerja pada logika 3,3 V. Echo HC-SR04 bisa 5 V; pasang pembagi tegangan/level shifter sebelum GPIO 35.
- Periksa tegangan modul IMU sebelum menghubungkan SDA/SCL.
- Uji arah motor dengan roda terangkat dan daya rendah. Ubah `invert=true` jika arah mekanik motor terbalik.

## Jalankan agent dan kendali

Di komputer ROS 2 yang dapat dijangkau melalui Wi-Fi:

```bash
ros2 run micro_ros_agent micro_ros_agent udp4 --port 8888
ros2 topic pub /cmd_vel geometry_msgs/msg/Twist \
  "{linear: {x: 0.15}, angular: {z: 0.0}}" -r 10
```

Topic firmware:

- Subscriber `/cmd_vel` — linear `x` dan angular `z`.
- Publisher `/imu/data` — percepatan, kecepatan sudut, dan orientasi.
- Publisher `/ultrasonic/range` — `sensor_msgs/msg/Range`.

## Perilaku dan batasan

- Kendali motor open-loop PWM; tidak ada encoder dan tidak ada PID kecepatan roda.
- Mapping awal membatasi linear ±0,35 m/s dan angular ±1,2 rad/s. PWM minimum awal 55/255; nilai ini perlu dikalibrasi pada chassis nyata.
- Motor berhenti setelah 500 ms tanpa perintah baru.
- Perintah maju diblokir jika jarak ultrasonic ≤0,55 m atau data range kedaluwarsa. Satu sensor depan tidak melindungi arah samping/belakang.
- Roll/pitch memakai complementary filter sederhana. Yaw dari integrasi gyro akan drift; IMU tidak mengukur posisi X/Y absolut.
- Pembacaan tanpa echo dianggap jarak maksimum. Sensor rusak dan tidak adanya pantulan belum dapat dibedakan dengan baik oleh antarmuka trigger/echo sederhana.
- `pulseIn` dapat menahan loop hingga 25 ms. Ini firmware prototipe, bukan sistem keselamatan final.

## Urutan uji

1. Roda terangkat dan motor tanpa beban; periksa kalibrasi IMU dan koneksi agent.
2. Periksa topic `/imu/data` serta `/ultrasonic/range`.
3. Uji motor satu per satu dengan PWM rendah dan pastikan arah benar.
4. Hentikan publisher `/cmd_vel` dan pastikan timeout mematikan motor.
5. Uji interlock dengan obstacle lunak di depan sensor.
6. Baru uji di lantai pada kecepatan rendah dengan akses mudah ke pemutus daya.
