# Pemanfaatan IMU MPU dan Sensor Ultrasonic

## IMU MPU

IMU menghasilkan data percepatan linear dan kecepatan sudut. Data gyro pada sumbu vertikal dapat membantu mengetahui seberapa cepat robot berputar. Orientasi yaw dapat diperkirakan dengan mengintegrasikan gyro, tetapi bias kecil akan menumpuk menjadi drift. Kalibrasi saat diam dan pemeriksaan tanda sumbu diperlukan.

IMU tidak mengukur posisi X/Y secara langsung. Mengintegrasikan percepatan dua kali untuk mendapatkan posisi menyebabkan kesalahan cepat membesar. Di simulasi, posisi dapat dibaca dari odometri roda Gazebo; itu bukan posisi yang dihitung dari IMU. Di perangkat keras tanpa encoder atau sumber posisi lain, jarak dan posisi hanya perkiraan.

Topic IMU simulasi saat ini adalah Gazebo Transport `/imu/data`:

```bash
gz topic -e -t /imu/data
```

## Satu ultrasonic di depan

Sensor simulasi menghadap sumbu maju robot dan menghasilkan satu ray jarak dalam rentang 0,02 sampai 4 m, pada 10 Hz. Ini pendekatan untuk sensor ultrasonic, bukan model akustik detail. Ukuran permukaan, sudut, bahan, dan bentuk objek nyata dapat membuat hasil sensor berbeda.

Topic sensor:

```bash
gz topic -e -t /ultrasonic/range
```

Node teleop menghentikan perintah maju pada jarak 0,55 m atau kurang. Data yang hilang atau terlalu lama juga memblokir gerak maju. Nilai ini adalah ambang simulasi awal dan harus disetel lagi berdasarkan kecepatan, jarak pengereman, pemasangan sensor, serta variasi pembacaan perangkat nyata.

Satu sensor depan tidak melindungi robot ketika mundur atau saat bagian samping bergerak ke arah rintangan. Perangkat keras sebaiknya memiliki perilaku berhenti lokal di ESP32, sehingga keselamatan dasar tidak bergantung pada Wi-Fi atau komputer remote.

## Posisi simulasi

Odometri Gazebo tersedia pada:

```bash
gz topic -e -t /model/even_robot/odometry
```

Lihat bagian `pose.position.x` dan `pose.position.y`. Pose ini berasal dari model differential-drive simulasi. Paket `ros_gz` belum tersedia di lingkungan pengembangan ini, sehingga IMU, ultrasonic, dan odometri masih berada di Gazebo Transport dan belum menjadi topic ROS untuk RViz2.
