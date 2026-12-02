# Wiring ESP32, L298N, IMU, dan Ultrasonic

Panduan ini cocok dengan pin map di [`firmware/esp32/esp32_robot.ino`](../firmware/esp32/esp32_robot.ino). Sebelum menyalakan daya, cocokkan label pin pada board dan modul Anda, karena pin di sini contoh dan tidak berlaku untuk semua board ESP32.

## Gambaran koneksi

```text
                      Wi-Fi / UDP
Komputer + Agent  <~~~~~~~~~~~~~~>  ESP32
                                     │
                 ┌───────────────────┼─────────────────┐
               I²C            GPIO PWM + arah     GPIO TRIG/ECHO
                 │                   │                 │
             IMU MPU        ┌────────┴────────┐    Ultrasonic
                            │                 │    (ECHO diturunkan ke 3,3 V)
                       L298N kiri        L298N kanan
                       ├ motor LF        ├ motor RF
                       └ motor LR        └ motor RR

Baterai motor ──► terminal suplai kedua L298N
GND baterai ──┬─ GND L298N kiri
              ├─ GND L298N kanan
              ├─ GND ESP32
              ├─ GND IMU
              └─ GND ultrasonic
```

Wi-Fi tidak butuh kabel sinyal, tetapi komputer dan ESP32 harus berada di jaringan yang bisa saling menjangkau.

## Motor ke dua modul L298N

Tiap motor memakai satu kanal. Lepas jumper ENA dan ENB di kedua modul. Kalau jumper dibiarkan, pin enable selalu HIGH dan PWM dari ESP32 tidak berpengaruh, sehingga motor hanya bisa berputar penuh.

| Motor | Modul / kanal | Enable (PWM) | Pin arah | Keluaran |
| --- | --- | --- | --- | --- |
| Kiri depan (LF) | L298N kiri, A | ENA → GPIO 25 | IN1 → 26, IN2 → 27 | OUT1, OUT2 |
| Kiri belakang (LR) | L298N kiri, B | ENB → GPIO 14 | IN3 → 16, IN4 → 17 | OUT3, OUT4 |
| Kanan depan (RF) | L298N kanan, A | ENA → GPIO 32 | IN1 → 33, IN2 → 18 | OUT1, OUT2 |
| Kanan belakang (RR) | L298N kanan, B | ENB → GPIO 19 | IN3 → 23, IN4 → 13 | OUT3, OUT4 |

Jika ada motor yang berputar terbalik, ubah `invert` untuk motor itu di struct awal sketch. Lakukan itu setelah logika diuji dengan roda terangkat, jangan langsung menukar kabel.

## IMU (I²C)

| ESP32 | IMU |
| --- | --- |
| GPIO 21 (SDA) | SDA |
| GPIO 22 (SCL) | SCL |
| 3V3 (atau sesuai datasheet modul) | VCC |
| GND | GND |

Firmware mengasumsikan alamat `0x68` dan register kompatibel MPU6050. Beberapa breakout menarik SDA/SCL ke 5 V lewat pull-up, jadi cek skema modul Anda karena jalur itu tidak boleh melebihi 3,3 V.

## Ultrasonic (TRIG/ECHO)

| ESP32 | Sensor |
| --- | --- |
| GPIO 4 | TRIG |
| GPIO 35 | ECHO, lewat pembagi tegangan |
| 5 V (sesuai sensor) | VCC |
| GND | GND |

Pembagi tegangan untuk ECHO 5 V:

```text
ECHO ──[1 kΩ]──┬── GPIO 35
               └──[2 kΩ]── GND
```

Hasilnya 5 × 2/(1+2) ≈ 3,3 V. Bila tidak punya resistor 2 kΩ, dua resistor 1 kΩ yang diseri bisa dipakai. Level shifter juga boleh. ECHO 5 V tidak boleh langsung ke GPIO ESP32.

## Daya dan ground

1. Sambungkan tiap motor ke OUT1/OUT2 atau OUT3/OUT4 pada kanal yang sesuai tabel.
2. Beri daya motor lewat terminal suplai L298N dengan tegangan yang cocok untuk motor. Ingat L298N menjatuhkan sekitar 1–2 V, jadi motor menerima lebih rendah dari baterai.
3. Satukan GND baterai, kedua L298N, ESP32, IMU, dan ultrasonic.
4. Hidupkan ESP32 dari USB atau buck converter yang sesuai. Jangan ambil daya motor dari pin 3V3 ESP32.
5. Periksa jumper regulator 5 V pada L298N. Jangan menyambung dua sumber 5 V yang bisa saling memberi arus balik.
6. Cek arus stall tiap motor terhadap batas L298N dan baterai. Satu motor per kanal menghindari motor paralel, tetapi rating tetap harus dicek.

## Daftar cek sebelum daya motor dinyalakan

- Roda terangkat dari lantai.
- Tidak ada GPIO ESP32 yang menerima 5 V.
- Polaritas baterai dan suplai L298N benar.
- Jumper ENA/ENB sudah dilepas.
- Ground bersama sudah dicek dengan multimeter, dan tidak ada hubungan singkat antara suplai motor dan pin logika.
- Mulai dari PWM rendah dan siapkan cara memutus daya dengan cepat.

Ini panduan prototipe. Sesuaikan dengan revisi board dan modul yang benar-benar Anda pakai.
