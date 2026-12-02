# L298N dan Kendali Motor Tanpa PID Kecepatan

## Kendali dasar

L298N adalah driver jembatan-H untuk mengatur arah putaran dan daya motor DC. ESP32 dapat mengatur dua masukan arah untuk setiap kanal motor dan sinyal enable ber-PWM untuk mengatur daya rata-rata. Empat motor dapat diatur sebagai dua sisi: motor kiri dan motor kanan.

Tabel logika umum satu kanal:

| IN1 | IN2 | Enable/PWM | Hasil umum |
| --- | --- | --- | --- |
| LOW | LOW | LOW | Motor berhenti/coast, bergantung modul dan wiring. |
| HIGH | LOW | PWM | Putaran satu arah dengan daya mengikuti duty cycle. |
| LOW | HIGH | PWM | Putaran arah sebaliknya. |
| HIGH | HIGH | apa saja | Rem elektrik pada banyak konfigurasi L298N. |

Pastikan tabel aktual dengan datasheet modul, wiring, dan jenis motor. Jangan menghubungkan motor langsung ke pin ESP32. Satukan ground ESP32 dan driver, gunakan catu daya motor yang sesuai, dan jangan menganggap keluaran regulator modul cocok untuk memberi daya ESP32.

## Mengapa tidak ada PID kecepatan motor

Tanpa encoder atau sensor kecepatan roda, ESP32 tidak mengetahui RPM aktual. PWM saja adalah kendali open-loop: duty cycle yang sama belum tentu menghasilkan kecepatan sama ketika beban, baterai, permukaan, atau motor berubah. Karena tidak ada pengukuran kecepatan sebagai umpan balik, PID kecepatan motor belum dapat dihitung dengan benar.

Ini tidak menghalangi pemakaian IMU. Kendali arah robot dapat memakai umpan balik yaw dari IMU untuk mengurangi perubahan arah yang tidak diinginkan. Kendali arah seperti itu berbeda dari PID RPM motor dan tetap perlu perhatian terhadap bias gyro serta drift. Versi awal dapat memakai kendali PWM sederhana dan koreksi arah yang dibatasi, lalu diuji bertahap.

## Simulasi sekarang

Gazebo menerima perintah gerak diferensial dan menggerakkan roda secara ideal. Simulasi belum memodelkan PWM ESP32, tegangan jatuh L298N, arus motor, dead zone, inersia listrik, atau variasi beban. Karena itu, keberhasilan gerak di Gazebo belum membuktikan nilai PWM perangkat keras sudah tepat.

## Tahap implementasi perangkat keras

1. Catat pin arah dan PWM untuk kanal kiri/kanan serta catu daya yang dipakai.
2. Uji satu motor pada PWM rendah dan pastikan arah putarannya benar.
3. Uji motor kiri dan kanan bersama, lalu ukur gerak lurus dan belok.
4. Kalibrasi PWM minimum agar motor mulai berputar, tanpa menganggap nilainya sebagai RPM pasti.
5. Tambahkan pembacaan IMU untuk orientasi dan logging yaw.
6. Baru setelah arah dan pembacaan sensor stabil, tambahkan koreksi arah yang dibatasi.

Jangan menyebut kontrol tersebut sebagai kendali kecepatan tertutup sebelum ada sensor kecepatan roda.
