# Wiring ESP32, L298N, dan HC-SR04

Wiring ini cocok dengan [`firmware/mobile_robot_ros`](../firmware/mobile_robot_ros/mobile_robot_ros.ino). Diagram lengkapnya ada di modul PDF (Gambar 5). Cocokkan label pin board dan modul Anda sebelum menyalakan daya.

## Gambaran

```text
Laptop ──USB──► ESP32 ── ENA 25, IN1 18, IN2 19 ──► L298N kanal A ─► motor kiri depan + belakang (paralel)
                  │   ── ENB 26, IN3 21, IN4 22 ──► L298N kanal B ─► motor kanan depan + belakang (paralel)
                  └── TRIG 32, ECHO 35 (via pembagi) ◄► HC-SR04

Baterai (+) ──[saklar]──► VM / +12V L298N
Baterai (−), GND L298N, GND ESP32, GND HC-SR04 : satu ground bersama
```

## ESP32 ke L298N

| Pin L298N | Pin ESP32 | Fungsi |
| --- | --- | --- |
| ENA | GPIO 25 | PWM 2 motor kiri (lepas jumper ENA) |
| IN1 | GPIO 18 | Arah kiri, bit A |
| IN2 | GPIO 19 | Arah kiri, bit B |
| ENB | GPIO 26 | PWM 2 motor kanan (lepas jumper ENB) |
| IN3 | GPIO 21 | Arah kanan, bit A |
| IN4 | GPIO 22 | Arah kanan, bit B |

Kalau jumper ENA/ENB dibiarkan, pin enable terhubung ke 5 V sehingga PWM tidak berpengaruh dan motor hanya berputar penuh.

## L298N ke motor

| Terminal | Motor | Catatan |
| --- | --- | --- |
| OUT1, OUT2 | Kiri depan + kiri belakang | Paralel (+ ke +, − ke −). Kedua roda searah saat maju. |
| OUT3, OUT4 | Kanan depan + kanan belakang | Sama. |

Bila satu roda terbalik, tukar dua kabel motor itu saja. Arus dua motor paralel dijumlahkan: perkiraan 0,5–0,7 A per kanal saat berjalan (batas L298N 2 A), tetapi arus stall lebih besar, jadi ukur pada motor Anda.

## HC-SR04 ke ESP32

| HC-SR04 | ESP32 |
| --- | --- |
| VCC | 5V / VIN |
| GND | GND |
| TRIG | GPIO 32 |
| ECHO | GPIO 35 lewat pembagi tegangan |

```text
ECHO (5 V) ──[1 kΩ]──┬──► GPIO 35
                     └──[2 kΩ]── GND
```

Hasil: 5 × 2/(1+2) ≈ 3,3 V. GPIO 35 input-only, cocok untuk ECHO. ECHO tidak boleh langsung ke GPIO.

## Catu daya

**Mode 1 — USB tercolok (micro-ROS Serial).**

1. Lepas jumper JP1 (5V Enable) di L298N, selain ENA dan ENB.
2. Baterai (+) ke VM/+12V L298N (lewat saklar), baterai (−) ke GND L298N.
3. Satukan GND L298N, ESP32, dan HC-SR04.
4. Pin 5V L298N ke 5V/VIN ESP32 (USB menyuplai 5 V untuk logika).

**Jangan** memasang JP1 sambil menghubungkan 5V L298N ke ESP32 saat USB tercolok: dua sumber 5 V akan beradu dan bisa merusak regulator L298N atau port USB.

**Mode 2 — tanpa USB** (butuh transport Wi-Fi, lihat [koneksi-wireless.md](koneksi-wireless.md)).

- Paling aman: buck converter 5 V (LM2596/MP1584) dari baterai ke 5V/VIN ESP32, 5V L298N (JP1 tetap dilepas), dan VCC HC-SR04.
- Baterai 2S tanpa buck: pasang JP1 supaya regulator onboard menyuplai 5 V. Pada 3S, gunakan buck converter karena tegangan masukan mendekati atau melewati batas regulator itu.
- Cabut kabel 5V L298N → ESP32 setiap kali akan mencolok USB untuk upload.

## Pilih baterai

| Baterai | V_MAX |
| --- | --- |
| 2S (7,4–8,4 V) | 170–200 |
| 3S (11,1–12,6 V) | 130–150 |

## Daftar cek sebelum daya motor dinyalakan

- Roda terangkat dari lantai.
- Tidak ada GPIO yang menerima 5 V.
- Polaritas baterai benar, jumper ENA/ENB dan JP1 sesuai mode.
- Ground bersama dicek dengan multimeter.
- Saklar ON/OFF mudah dijangkau. Mulai dari PWM rendah.

Varian lanjutan dengan 2 L298N dan IMU memakai pin berbeda; lihat [firmware/lanjutan/esp32_robot/README.md](../firmware/lanjutan/esp32_robot/README.md).
