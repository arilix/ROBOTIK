# L298N dan Kendali Motor

## Cara kerja satu kanal

L298N adalah driver H-bridge. Tiap kanal butuh dua pin arah (IN) dan satu pin enable (EN) yang diberi PWM. Pin arah menentukan polaritas motor, pin enable menentukan besar daya.

| IN1 | IN2 | EN (PWM) | Hasil umum |
| --- | --- | --- | --- |
| HIGH | LOW | PWM | Berputar satu arah, daya sesuai duty cycle. |
| LOW | HIGH | PWM | Berputar ke arah sebaliknya. |
| LOW | LOW | apa saja | Motor dilepas dan berhenti perlahan (coast). |
| HIGH | HIGH | apa saja | Motor direm secara elektrik pada banyak modul. |

Perilaku bisa berbeda antarmodul, jadi cek datasheet modul Anda. Aturan wajib: motor tidak boleh disambung ke pin ESP32, semua ground disatukan, dan jumper ENA/ENB dilepas supaya PWM berpengaruh.

## Pemakaian di robot ini

Satu modul, dua kanal, empat motor:

| Kanal | Pin ESP32 | Motor (paralel) |
| --- | --- | --- |
| A (OUT1/OUT2) | ENA 25, IN1 18, IN2 19 | Kiri depan + kiri belakang |
| B (OUT3/OUT4) | ENB 26, IN3 21, IN4 22 | Kanan depan + kanan belakang |

Memparalelkan dua motor menjumlahkan arusnya. Panduan acuan memperkirakan 250–350 mA per motor saat berjalan (sekitar 0,5–0,7 A per kanal, di bawah batas 2 A). Arus saat roda tertahan bisa beberapa kali lipat, jadi ukur sendiri pada motor Anda. Bila satu roda berputar berlawanan dengan pasangannya, tukar dua kabel motor itu saja.

## PWM di firmware

PWM 1 kHz, 8 bit (0–255). Perintah `lin` dan `ang` dicampur menjadi `vL = lin − ang`, `vR = lin + ang`, dipotong ke −1…1, lalu:

```text
|v| < DEAD (0,05)  → PWM 0
selain itu         → PWM = map(|v|, 0,05…1,  V_MIN…V_MAX) = 80…200
```

`map()` Arduino berhitung bilangan bulat. Contoh:

| lin | ang | vL | vR | PWM kiri | PWM kanan |
| --- | --- | --- | --- | --- | --- |
| 0,4 | 0 | 0,4 | 0,4 | 124 | 124 |
| −0,5 | 0,2 | −0,7 | −0,3 | 162 | 111 |
| 0 | 0,5 | −0,5 | 0,5 | 136 | 136 |

## Memilih V_MAX

| Baterai | Tegangan | V_MAX |
| --- | --- | --- |
| 2S Li-Ion | 7,4 V nominal, 8,4 V penuh | 170–200 |
| 3S Li-Ion | 11,1 V nominal, 12,6 V penuh | 130–150 |

Motor 6 V pada baterai 3S dan V_MAX 140 menerima rata-rata sekitar 12,6 × 140/255 ≈ 6,9 V sebelum jatuh tegangan L298N. Naikkan sedikit `V_MIN` (90–100) bila motor lemah saat baterai turun.

## Mengapa belum ada PID kecepatan

PID kecepatan menghitung koreksi dari selisih RPM target dan RPM terukur. Tanpa encoder, tidak ada RPM terukur. PWM yang sama bisa menghasilkan kecepatan berbeda saat baterai turun, beban bertambah, atau lantai berubah. Jangan menyebut kendali ini kendali kecepatan tertutup sebelum ada sensor kecepatan roda.

## Tahap uji hardware

1. Angkat roda. Upload `firmware/robot_test/robot_test.ino`.
2. Pastikan saat "MAJU" keempat roda maju serentak. Tukar dua kabel motor yang terbalik.
3. Catat PWM terkecil yang memutar tiap motor, untuk menyetel `V_MIN`.
4. Baru jalankan firmware micro-ROS dan uji di lantai pada kecepatan rendah.
