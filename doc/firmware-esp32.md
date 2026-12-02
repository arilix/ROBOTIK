# Firmware ESP32 dan micro-ROS

Firmware utama: [`firmware/mobile_robot_ros/mobile_robot_ros.ino`](../firmware/mobile_robot_ros/mobile_robot_ros.ino) (Kode 6.1). Pengujian awal tanpa ROS: [`firmware/robot_test/robot_test.ino`](../firmware/robot_test/robot_test.ino) (Kode 5.2). Keduanya belum dikompilasi di board fisik oleh penyusun repositori ini, jadi lakukan uji bertahap.

## Fungsi

- Menerbitkan `/ultrasonic_distance` (`std_msgs/Float32`, cm) setiap 100 ms. Nilai −1 berarti tidak ada echo dalam 30 ms.
- Berlangganan `/cmd_vel` (`geometry_msgs/Twist`) dan melakukan mixing `vL = lin − ang`, `vR = lin + ang` (dipotong −1…1).
- Mengubah |v| menjadi PWM 80–200 (`V_MIN`–`V_MAX`), dengan dead band `DEAD = 0,05`.
- Watchdog: motor berhenti bila tidak ada perintah selama 500 ms.
- Kompatibel ESP32 Arduino Core 2.x dan 3.x (`ESP_ARDUINO_VERSION_MAJOR`).
- Bila inisialisasi micro-ROS gagal, motor dihentikan dan LED di GPIO 2 berkedip cepat.

## Pin

| Fungsi | GPIO |
| --- | --- |
| ENA / IN1 / IN2 (kiri) | 25 / 18 / 19 |
| ENB / IN3 / IN4 (kanan) | 26 / 21 / 22 |
| TRIG / ECHO | 32 / 35 |
| LED | 2 |

## Parameter penting

| Konstanta | Nilai | Arti |
| --- | --- | --- |
| `V_MAX` | 200 | PWM tertinggi. Turunkan ke 130–150 untuk baterai 3S. |
| `V_MIN` | 80 | PWM terkecil yang memutar motor. Naikkan bila motor lemah. |
| `DEAD` | 0,05 | Perintah di bawah ini dianggap nol. |
| `CMD_TIMEOUT_MS` | 500 | Batas waktu watchdog. |
| `PWM_FREQ` | 1000 | Frekuensi PWM (Hz). |

## Upload

Arduino IDE: board **ESP32 Dev Module**, Partition Scheme **Huge APP (3MB No OTA/1MB SPIFFS)**, library `micro_ros_arduino` v2.0.7-humble. Arduino CLI:

```powershell
$FQBN = "esp32:esp32:esp32:PartitionScheme=huge_app"
arduino-cli compile --fqbn $FQBN firmware\mobile_robot_ros
arduino-cli upload  --fqbn $FQBN --port COM3 firmware\mobile_robot_ros
```

Partition Scheme Huge APP penting karena library micro-ROS besar. Cara menjalankan Agent dan node ada di [panduan-menjalankan-robot.md](panduan-menjalankan-robot.md).

## Batasan

- Tidak ada pengaman jarak di firmware. Keputusan menghindar ada di node `obstacle_avoider` di laptop.
- `pulseIn` menahan loop hingga 30 ms.
- Open-loop: tidak ada encoder dan tidak ada PID kecepatan.
- Ini firmware prototipe, bukan sistem keselamatan final. Uji dengan roda terangkat lebih dulu.

Varian lanjutan (Wi-Fi, 2 L298N, IMU, pengaman jarak lokal) ada di [firmware/lanjutan/esp32_robot](../firmware/lanjutan/esp32_robot/README.md).
