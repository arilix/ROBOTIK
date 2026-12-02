# Wiring ESP32, L298N, IMU, dan Ultrasonic

Dokumen ini menjelaskan wiring contoh yang cocok dengan pin map di [`firmware/esp32/esp32_robot.ino`](../firmware/esp32/esp32_robot.ino). Periksa label pin board dan modul sebelum menyambungkan daya. Pin yang tercantum bukan konfigurasi universal untuk semua board ESP32.

## Diagram koneksi

```text
                         Wi-Fi / UDP
Komputer ROS 2 + Agent  <~~~~~~~~~~~~>  ESP32
                                         │
                    ┌────────────────────┼──────────────────┐
                    │                    │                  │
                  I2C                  GPIO PWM/arah      GPIO TRIG/ECHO
                    │                    │                  │
                IMU MPU             ┌────┴─────┐       Ultrasonic
                                    │          │       (ECHO level-shift)
                              L298N kiri  L298N kanan
                              ├─ motor LF  ├─ motor RF
                              └─ motor LR  └─ motor RR

Baterai motor ──► suplai motor kedua modul L298N
GND baterai ─────┬─ GND L298N kiri
                 ├─ GND L298N kanan
                 ├─ GND ESP32
                 ├─ GND IMU
                 └─ GND ultrasonic
```

Wi-Fi tidak memerlukan kabel sinyal ke komputer, tetapi komputer dan ESP32 harus berada pada jaringan yang dapat saling menjangkau.

## Pemetaan motor ke dua modul L298N

Firmware memakai satu kanal H-bridge untuk setiap motor. Lepas jumper enable ENA/ENB pada kedua modul agar ESP32 dapat memberi PWM.

| Motor | Modul/kanal | Enable PWM | IN arah | Keluaran ke motor |
| --- | --- | --- | --- | --- |
| Kiri depan (LF) | L298N kiri, A | ENA → GPIO 25 | IN1 → GPIO 26, IN2 → GPIO 27 | OUT1 dan OUT2 |
| Kiri belakang (LR) | L298N kiri, B | ENB → GPIO 14 | IN3 → GPIO 16, IN4 → GPIO 17 | OUT3 dan OUT4 |
| Kanan depan (RF) | L298N kanan, A | ENA → GPIO 32 | IN1 → GPIO 33, IN2 → GPIO 18 | OUT1 dan OUT2 |
| Kanan belakang (RR) | L298N kanan, B | ENB → GPIO 19 | IN3 → GPIO 23, IN4 → GPIO 13 | OUT3 dan OUT4 |

Jika satu motor berputar terbalik karena pemasangan kabel atau orientasi motor, ubah nilai `invert` motor tersebut pada struct di awal sketch. Jangan langsung membalik wiring ketika logic masih belum diuji dengan roda terangkat.

## Koneksi IMU MPU melalui I2C

| ESP32 | IMU |
| --- | --- |
| GPIO 21 (SDA) | SDA |
| GPIO 22 (SCL) | SCL |
| 3V3 atau supply modul yang sesuai datasheet | VCC |
| GND | GND |

Firmware mengasumsikan alamat I2C `0x68` dan register kompatibel MPU6050. Pastikan modul tidak menarik jalur SDA/SCL ke 5 V. Tegangan suplai breakout berbeda-beda; ikuti dokumentasi modul, bukan hanya nama chip.

## Koneksi ultrasonic trigger/echo

| ESP32 | Sensor |
| --- | --- |
| GPIO 4 | TRIG |
| GPIO 35 | ECHO melalui pembagi tegangan/level shifter bila ECHO 5 V |
| 5 V atau supply yang sesuai sensor | VCC |
| GND | GND |

Contoh pembagi tegangan untuk ECHO 5 V:

```text
Sensor ECHO ──[1 kΩ]──┬── GPIO 35 ESP32
                      └──[2 kΩ]── GND
```

Pembagi tersebut menurunkan sinyal 5 V menjadi sekitar 3,3 V. Gunakan level shifter yang sesuai jika sensor atau lingkungan membutuhkan solusi yang lebih kuat. Jangan menghubungkan ECHO 5 V langsung ke GPIO ESP32.

## Distribusi daya dan ground

1. Sambungkan motor ke OUT1/OUT2 atau OUT3/OUT4 pada kanal yang sesuai.
2. Beri daya motor melalui terminal suplai motor L298N dengan tegangan yang cocok untuk motor.
3. Hubungkan GND sumber motor, kedua L298N, ESP32, IMU, dan ultrasonic sebagai ground bersama.
4. Daya ESP32 sebaiknya berasal dari USB atau regulator/buck yang sesuai. Jangan memberi daya motor dari pin 3V3 ESP32.
5. Periksa konfigurasi regulator 5 V dan jumper pada modul L298N. Hindari menghubungkan dua sumber 5 V yang dapat saling memberi daya balik.
6. Periksa arus stall tiap motor dan kemampuan kanal/termal L298N. Satu motor per kanal pada dua modul menghindari pemasangan dua motor paralel ke kanal yang sama, tetapi tetap perlu mengecek rating motor dan driver.

## Sebelum daya motor dinyalakan

- Angkat roda dari lantai untuk uji arah pertama.
- Pastikan tidak ada GPIO ESP32 yang menerima 5 V.
- Pastikan polaritas baterai dan suplai L298N benar.
- Pastikan enable PWM tidak masih dijumper HIGH.
- Periksa kontinuitas ground bersama dan tidak ada hubungan singkat antara suplai motor dan GPIO.
- Mulai dari PWM rendah dan sediakan cara memutus daya dengan cepat.

Konfigurasi ini adalah panduan prototipe. Sesuaikan berdasarkan revisi board ESP32, modul L298N, motor, IMU, dan sensor yang benar-benar digunakan.
