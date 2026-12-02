# Pemanfaatan IMU dan Sensor Ultrasonic

## IMU

IMU memberi dua jenis data: kecepatan sudut dari gyroscope dan percepatan dari accelerometer. Gyro sumbu vertikal memberi tahu seberapa cepat robot berputar. Menjumlahkannya terhadap waktu menghasilkan yaw, tetapi karena gyro selalu punya bias kecil, yaw lama-lama melenceng (drift). Contoh: bias 0,5°/detik berarti penyimpangan 30° dalam satu menit meski robot diam. Karena itu gyro dikalibrasi saat robot diam (firmware mengambil 400 sampel di awal) dan tanda sumbunya perlu dicek.

Posisi X/Y tidak bisa diambil dari IMU. Percepatan harus diintegrasikan dua kali, dan offset 0,05 m/s² saja sudah menghasilkan sekitar 2,5 m kesalahan setelah 10 detik. Di simulasi, posisi berasal dari odometri roda Gazebo, bukan dari IMU. Di hardware tanpa encoder, jarak dan posisi hanya perkiraan kasar.

Membaca IMU di simulasi:

```bash
gz topic -e -t /imu/data
```

## Ultrasonic

Sensor mengukur waktu pulang-pergi gelombang suara, lalu jaraknya `d = c × Δt / 2` (c ≈ 343 m/s). Waktu 3,2 ms berarti sekitar 0,55 m, tepat ambang berhenti robot.

Di simulasi, sensor ini berupa satu ray yang menghadap ke depan, dengan rentang 0,02–4 m pada 10 Hz. Ini pendekatan sederhana, bukan model akustik, jadi sudut dan bahan permukaan nyata bisa membuat hasil hardware berbeda.

```bash
gz topic -e -t /ultrasonic/range
```

Teleop menghentikan perintah maju pada jarak 0,55 m atau kurang, dan juga bila data hilang atau terlalu lama. Angka 0,55 m hanya nilai awal. Jarak aman yang sebenarnya bergantung pada kecepatan, bobot, dan waktu respons, sehingga harus diukur di robot dan diberi margin.

Satu sensor depan tidak melindungi saat robot mundur atau saat sisinya mendekati rintangan. Di hardware, pengaman berhenti harus berjalan di ESP32 sendiri supaya tidak bergantung pada Wi-Fi atau komputer.

## Posisi di simulasi

```bash
gz topic -e -t /model/even_robot/odometry
```

Baca `pose.position.x` dan `pose.position.y`. Nilai ini dihitung plugin differential drive dari putaran roda simulasi. Karena `ros_gz` belum tersedia, IMU, ultrasonic, dan odometri masih di Gazebo Transport dan belum menjadi topic ROS untuk RViz2.
