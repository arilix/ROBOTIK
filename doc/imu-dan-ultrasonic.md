# Sensor Ultrasonic dan IMU

Ultrasonic adalah sensor utama robot ini. IMU tidak dipakai pada rancangan utama, dan dibahas di bagian akhir sebagai bahan lanjutan.

## Ultrasonic HC-SR04

ESP32 memberi pulsa sekitar 10 µs ke TRIG. Sensor memancarkan gelombang ultrasonik, dan pin ECHO tetap HIGH selama menunggu pantulan. Lama ECHO HIGH adalah waktu pulang-pergi, jadi:

```text
jarak (cm) = t (µs) × 0,034 / 2
```

Contoh: t = 1470 µs → ≈ 25 cm (batas aman). `pulseIn` menunggu paling lama 30 ms (≈ 5 m); bila tidak ada pantulan, firmware melaporkan −1. Pembacaan dikirim ke `/ultrasonic_distance` (`std_msgs/Float32`, cm) 10 kali per detik.

Hal yang memengaruhi hasil: permukaan miring memantulkan suara ke arah lain, bahan lunak menyerapnya, dan sensor hanya melihat sektor sempit di depan. Karena itu ECHO −1 dan "tidak ada benda" tidak bisa dibedakan, dan node memperlakukan −1 sebagai kondisi berhenti.

ECHO bertegangan 5 V, sehingga wajib diturunkan ke 3,3 V sebelum GPIO 35: ECHO → 1 kΩ → GPIO 35, dan titik itu → 2 kΩ → GND (5 × 2/3 ≈ 3,3 V).

Memantau sensor:

```bash
ros2 topic echo /ultrasonic_distance
```

Ambang 25 cm di node dapat diubah tanpa edit kode:

```bash
ros2 run ultrasonic_mobile_robot obstacle_avoider --ros-args -p jarak_aman_cm:=35.0
```

Ambang hanyalah titik awal. Jarak aman bergantung pada kecepatan, bobot, dan waktu respons, jadi ukur jarak henti di robot dan beri margin.

## IMU (bahan lanjutan)

IMU memberi kecepatan sudut (gyroscope) dan percepatan (accelerometer). Gyro sumbu vertikal bisa dijumlahkan terhadap waktu menjadi yaw, tetapi bias kecil menumpuk (drift): bias 0,5°/detik menyimpang 30° dalam semenit meski robot diam. Karena itu gyro dikalibrasi saat diam, dan yaw tidak dipercaya untuk waktu lama.

Posisi X/Y tidak bisa diambil dari IMU. Percepatan harus diintegrasikan dua kali, dan offset 0,05 m/s² menghasilkan sekitar 2,5 m kesalahan setelah 10 detik. Untuk posisi, IMU dipasangkan dengan encoder roda.

Varian firmware lanjutan ([firmware/lanjutan/esp32_robot](../firmware/lanjutan/esp32_robot/README.md)) membaca IMU berregister MPU6050 (alamat I²C `0x68`) dan menerbitkan `/imu/data`. Nama "MPU 4050" pada dokumen proyek perlu dicocokkan dengan tulisan pada chip. Pada simulasi Gazebo, IMU dan ultrasonic ada di Gazebo Transport (`/imu/data`, `/ultrasonic/range`); lihat [panduan-simulasi.md](panduan-simulasi.md).
