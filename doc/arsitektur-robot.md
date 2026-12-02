# Arsitektur Robot Mobile

## Tujuan

Workspace ini adalah tahap awal robot mobile empat roda: simulasi di Gazebo lebih dulu, lalu hardware berbasis ESP32, driver L298N, satu IMU, dan satu ultrasonic menghadap depan. Komunikasi Wi-Fi dengan micro-ROS dipakai untuk menghubungkan robot ke ROS 2.

## Komponen dan perannya

| Komponen | Peran |
| --- | --- |
| ESP32 | Menerima perintah, mengatur pin arah dan PWM motor, membaca sensor. |
| L298N (2 modul) | Menyalurkan daya baterai ke motor sesuai sinyal arah dan PWM dari ESP32. |
| IMU | Mengukur percepatan dan kecepatan sudut; dipakai untuk orientasi dan perubahan arah. |
| Ultrasonic depan | Mengukur jarak ke benda di depan; dasar pengaman gerak maju. |
| Gazebo Sim | Mensimulasikan gerak, sensor, dan obstacle. |
| RViz2 | Menampilkan model URDF dan TF. Belum mengikuti posisi robot di Gazebo. |

## Alur kendali di simulasi

```text
Keyboard WASD ─► teleop_wasd.py ─► /safe_cmd_vel ─► DiffDrive Gazebo ─► robot
                      ▲
                      └── /ultrasonic/range (blokir maju bila dekat)
```

Skrip teleop membaca tombol, memeriksa jarak depan, lalu menerbitkan perintah ke `/safe_cmd_vel`. Plugin DiffDrive mengubahnya menjadi putaran roda. Bila jarak depan 0,55 m atau kurang, atau data sensor hilang atau kedaluwarsa, komponen maju diubah menjadi nol. Mundur dan belok tetap boleh karena sensor hanya menghadap depan, dan operator butuh cara untuk keluar dari jalan buntu.

## Alur hardware

```text
Komputer ROS 2 + micro-ROS Agent ◄── Wi-Fi/UDP ──► ESP32
                                                    ├── PWM + arah ─► L298N ─► 4 motor
                                                    ├── I²C ◄─ IMU
                                                    └── TRIG/ECHO ◄─► ultrasonic
```

Pin dan wiring contoh ada di [wiring-esp32-l298n.md](wiring-esp32-l298n.md), dan perilaku firmware di [firmware-esp32.md](firmware-esp32.md).

## Batasan keselamatan

Pengaman pada teleop simulasi tidak otomatis berlaku di hardware. Di robot nyata, keputusan berhenti harus dijalankan di ESP32 dengan timeout perintah, timeout sensor, dan idealnya tombol stop fisik. Satu sensor depan tidak melihat samping dan belakang, jadi robot tetap perlu diawasi saat diuji.
