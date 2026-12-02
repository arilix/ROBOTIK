# L298N dan Kendali Motor Tanpa PID Kecepatan

## Cara kerja satu kanal

L298N adalah driver H-bridge. Tiap kanal membutuhkan dua pin arah (IN1, IN2) dan satu pin enable (EN) yang diberi PWM. Pin arah menentukan polaritas motor, pin enable menentukan seberapa besar daya yang lewat.

| IN1 | IN2 | Enable / PWM | Hasil umum |
| --- | --- | --- | --- |
| HIGH | LOW | PWM | Berputar satu arah, daya sesuai duty cycle. |
| LOW | HIGH | PWM | Berputar ke arah sebaliknya. |
| LOW | LOW | apa saja | Motor dilepas dan berhenti perlahan (coast). |
| HIGH | HIGH | apa saja | Motor direm secara elektrik pada banyak modul. |

Kebiasaan tiap modul bisa berbeda, jadi cek datasheet modul Anda. Aturan wajib: motor tidak boleh disambung langsung ke pin ESP32, ground ESP32 dan L298N harus disatukan, dan catu motor harus sesuai tegangan motor. Pin 5 V pada modul L298N bukan sumber yang tepat untuk menghidupkan ESP32.

## Contoh PWM di firmware

Firmware memakai PWM 20 kHz, 8 bit (0–255), dengan `PWM_MIN_START = 55`. Artinya perintah sekecil apa pun yang tidak nol langsung diberi duty 55 supaya motor sempat berputar melawan gesekan gearbox. Pemetaannya:

```text
duty = 55 + |nilai| × (255 − 55)      nilai ∈ [−1, 1]
```

Nilai 0,5 menghasilkan duty 155, bukan 128. Angka 55 hanya titik awal; nilai sebenarnya harus diukur pada motor Anda.

## Mengapa belum ada PID kecepatan

PID kecepatan menghitung koreksi dari selisih antara RPM target dan RPM terukur. Tanpa encoder, ESP32 tidak punya RPM terukur. PWM yang sama bisa menghasilkan kecepatan berbeda ketika baterai turun, beban bertambah, atau lantainya berubah, dan tidak ada yang melaporkannya ke pengendali. Menjalankan PID di kondisi ini sama saja menebak.

Ini tidak melarang pemakaian IMU. Yaw dari IMU bisa dipakai menjaga arah hadap, dan itu kendali yang berbeda dari PID RPM. Hati-hati dengan bias gyro dan drift. Versi awal sebaiknya cukup PWM sederhana, lalu koreksi arah ditambahkan bertahap dan dibatasi besarnya.

## Simulasi vs hardware

Gazebo menggerakkan roda secara ideal. Ia belum memodelkan PWM ESP32, tegangan yang jatuh di L298N, arus motor, dead zone, atau variasi beban. Keberhasilan di Gazebo membuktikan logika perintahnya benar, tetapi belum membuktikan nilai PWM di hardware sudah pas.

## Tahap uji hardware

1. Catat pin arah, pin PWM, dan catu daya tiap kanal.
2. Dengan roda terangkat, uji satu motor pada PWM rendah dan pastikan arah putarnya benar.
3. Uji motor kiri dan kanan bersama, lalu ukur gerak lurus dan belok di lantai.
4. Cari PWM minimum agar tiap motor mulai berputar. Ini nilai uji, bukan RPM.
5. Aktifkan pembacaan IMU untuk mencatat yaw.
6. Setelah arah dan pembacaan stabil, baru tambahkan koreksi arah yang dibatasi.

Sebelum ada sensor kecepatan roda, jangan menyebut kendali ini kendali kecepatan tertutup.
