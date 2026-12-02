# Arsitektur Robot Mobile

## Gambaran

Robot 4 roda yang digerakkan satu L298N, dikendalikan ESP32, dengan satu sensor jarak HC-SR04 di depan. Laptop menjalankan ROS 2 Humble dan micro-ROS Agent; ESP32 terhubung lewat USB Serial 115200 baud.

## Komponen dan perannya

| Komponen | Peran |
| --- | --- |
| ESP32 DevKit V1 | Menerima `/cmd_vel`, mengatur pin arah dan PWM, membaca HC-SR04, menerbitkan jarak. |
| L298N (1 modul) | Menyalurkan daya baterai ke motor. Kanal A untuk dua motor kiri, kanal B untuk dua motor kanan. |
| HC-SR04 | Mengukur jarak benda di depan. ECHO diturunkan ke 3,3 V dengan pembagi 1 kΩ / 2 kΩ. |
| Baterai Li-Ion | Daya motor (2S atau 3S). |
| Laptop | micro-ROS Agent, node `obstacle_avoider`, teleop, dan monitor topic. |

## Alur data

```text
HC-SR04 ─► ESP32 ──/ultrasonic_distance (Float32, cm, 10 Hz)──► obstacle_avoider
                                                                      │
ESP32 ◄──────────────/cmd_vel (Twist)────────────────────────────────┘
  │ mixing: vL = lin − ang, vR = lin + ang
  ▼
L298N ─► 2 motor kiri (OUT1/2) + 2 motor kanan (OUT3/4)
```

Logika node: jarak < 25 cm → `linear.x = −0,5`, `angular.z = 0,2` (mundur sambil belok kiri); jarak ≥ 25 cm → `linear.x = 0,4` (maju); jarak −1 (tidak ada echo) → berhenti.

## Pengaman

- **Watchdog 500 ms** di firmware: tanpa `/cmd_vel` baru, motor berhenti.
- Node mengirim Twist nol saat keluar.
- Keputusan menghindar ada di laptop, bukan di ESP32. Bila ada sumber lain yang mengirim "maju", firmware tidak menahannya.
- Hanya sisi depan terpantau. Mundur ke arah belakang tidak dijaga.
- `pulseIn` menahan loop hingga 30 ms saat menunggu echo.

Pengaman jarak lokal di ESP32 tersedia pada varian lanjutan ([firmware/lanjutan/esp32_robot](../firmware/lanjutan/esp32_robot/README.md)).

## Bahan lanjutan

IMU, firmware Wi-Fi dengan 2 L298N, dan simulasi Gazebo dibahas di [imu-dan-ultrasonic.md](imu-dan-ultrasonic.md), [koneksi-wireless.md](koneksi-wireless.md), dan [panduan-simulasi.md](panduan-simulasi.md).
