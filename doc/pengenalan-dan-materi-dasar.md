# Pengenalan dan Materi Dasar Robot Mobile

Dokumen ini memperkenalkan konsep yang dipakai pada workspace Even Robot. Materinya ditujukan sebagai pijakan sebelum merakit hardware ESP32, L298N, motor, IMU MPU, dan sensor ultrasonic.

## 1. Apa itu robot mobile?

Robot mobile adalah robot yang dapat berpindah tempat menggunakan roda atau mekanisme gerak lain. Robot ini menerima perintah, menggerakkan aktuator, lalu membaca sensor untuk mengetahui kondisi di sekitarnya.

Pada proyek ini, robot memakai empat roda dan gerak differential drive: roda kiri dan roda kanan dikendalikan sebagai dua kelompok. Jika kedua sisi bergerak ke depan dengan kecepatan mirip, robot maju. Jika kecepatannya berbeda, robot membelok. Jika satu sisi maju dan sisi lain mundur, robot dapat berputar di tempat.

## 2. Gambaran alur sistem

```text
Operator
   │ perintah gerak melalui Wi-Fi
   ▼
ESP32 ─── PWM dan arah ───► L298N ───► Motor kiri dan kanan
  ▲                                │
  ├──────────── IMU MPU ◄───────────┘ gerakan robot
  └────────── Ultrasonic: jarak obstacle depan
```

ESP32 bertindak sebagai pengendali. L298N menangani arus motor, karena pin ESP32 tidak dirancang untuk memberi daya langsung ke motor. Sensor mengirim informasi kembali ke pengendali. Perangkat lunak dapat memakai informasi itu untuk menolak perintah yang berbahaya, seperti terus maju ketika ada obstacle dekat.

## 3. Bagian utama robot

### ESP32

ESP32 adalah mikrokontroler dengan Wi-Fi dan GPIO. GPIO dapat mengatur arah motor dan mengeluarkan sinyal PWM. ESP32 menjalankan logika lokal agar fungsi dasar robot tetap berjalan meskipun koneksi remote terganggu.

### Motor DC dan roda

Motor DC mengubah energi listrik menjadi putaran. Arah dan kecepatannya dipengaruhi polaritas serta daya yang diberikan. Perbedaan kecil antara motor, beban, baterai, dan permukaan dapat membuat sisi kiri dan kanan bergerak dengan kecepatan berbeda.

### Driver L298N

L298N adalah driver motor dual H-bridge. Satu modul umum dapat mengendalikan dua kanal motor; motor di sisi kiri dapat diparalelkan sebagai satu kelompok dan sisi kanan sebagai kelompok lain, selama arus total masih sesuai batas modul dan motor.

L298N bukan pengendali PID. ESP32 menentukan arah dan duty cycle PWM; L298N mengalihkan daya ke motor. Driver ini memiliki rugi tegangan dan dapat menjadi panas. Pastikan arus motor dan pendinginan sesuai, serta gunakan catu daya motor yang memadai.

### IMU MPU

IMU mengukur percepatan dan kecepatan sudut. Gyroscope dapat mengetahui seberapa cepat robot berputar. Dengan mengintegrasikan kecepatan sudut, perangkat lunak dapat memperkirakan perubahan arah/yaw. Bias gyro akan terakumulasi, sehingga estimasi arah dapat drift.

Accelerometer mengukur percepatan termasuk gravitasi. IMU tidak mengukur posisi X/Y secara langsung. Mengintegrasikan percepatan untuk mendapatkan kecepatan lalu posisi akan menumpuk kesalahan dengan cepat. Untuk posisi yang lebih baik, robot biasanya menggabungkan IMU dengan encoder roda atau sumber posisi lain.

### Sensor ultrasonic

Sensor ultrasonic mengirim gelombang suara dan mengukur waktu pantulan untuk memperkirakan jarak ke objek. Pembacaannya dipengaruhi sudut permukaan, bahan, bentuk objek, dan lingkungan. Sensor satu arah di depan hanya melihat area di depan robot; sensor itu tidak mengetahui obstacle di sisi atau belakang.

## 4. Istilah kendali motor

### PWM dan duty cycle

PWM (Pulse Width Modulation) mengatur proporsi waktu sinyal berada pada kondisi aktif. Duty cycle 30% berarti sinyal aktif kira-kira 30% dari setiap periode. Dalam praktiknya ini mengatur daya rata-rata motor, bukan menetapkan RPM yang pasti.

### Open-loop dan closed-loop

- **Open-loop:** pengendali memberi PWM tanpa mengukur kecepatan roda. Ini pendekatan yang sesuai untuk tahap awal tanpa encoder.
- **Closed-loop:** pengendali membandingkan kecepatan aktual dengan target, lalu mengoreksi keluaran berdasarkan selisih. Kendali PID kecepatan membutuhkan pembacaan kecepatan, biasanya dari encoder.

IMU tetap dapat dipakai tanpa encoder, misalnya untuk mengamati yaw dan melakukan koreksi arah sederhana. Koreksi arah memakai umpan balik orientasi, tetapi tidak menjadikan kecepatan masing-masing motor terukur.

## 5. ROS 2 dan micro-ROS

ROS 2 adalah kerangka kerja untuk menyambungkan program robot melalui pesan dan topic. Contoh konsep dasarnya:

- **Node:** satu program atau fungsi, misalnya pengendali teleop atau pembaca sensor.
- **Topic:** kanal untuk mengirim data seperti perintah kecepatan atau pembacaan sensor.
- **Publisher:** node yang mengirim pesan.
- **Subscriber:** node yang menerima pesan.
- **Message:** struktur data pesan, misalnya kecepatan linear dan rotasi.

micro-ROS membawa pola komunikasi ROS 2 ke mikrokontroler yang sumber dayanya terbatas. Dalam rancangan ini ESP32 menjalankan client micro-ROS dan berkomunikasi dengan micro-ROS agent di komputer melalui jaringan. Wi-Fi membawa pesan, tetapi logika berhenti dasar sebaiknya tetap tersedia di ESP32.

Pada workspace saat ini firmware ESP32, agent micro-ROS, dan bridge Gazebo ke ROS belum dibuat. Teleop simulasi memakai Gazebo Transport secara langsung.

Firmware prototipe sekarang menggunakan Wi-Fi/UDP karena integrasinya ditujukan ke ROS 2 melalui micro-ROS Agent. BLE lebih cocok untuk remote langsung jarak dekat, tetapi memerlukan protokol aplikasi tersendiri. Lihat [perbandingan Wi-Fi dan BLE](koneksi-wireless.md).

## 6. Gazebo Sim dan RViz2

- **Gazebo Sim** menjalankan dunia simulasi, fisika, model robot, sensor, dan obstacle. Robot dapat bergerak dan bertabrakan di lingkungan ini.
- **URDF/Xacro** mendeskripsikan link, joint, bentuk, dan hubungan bagian robot.
- **RViz2** menampilkan model robot, TF, dan data ROS. RViz2 bukan simulator fisika.
- **Odometri** memperkirakan perubahan posisi dan arah dari gerak roda. Dalam simulasi ini, odometri dihasilkan oleh plugin differential drive Gazebo.

Saat ini model RViz2 belum mengikuti pose robot di Gazebo, karena `ros_gz` bridge belum tersedia. Gazebo masih menyediakan IMU, ultrasonic, dan odometri melalui Gazebo Transport.

## 7. Pengenalan workspace ini

Paket `even_robot_description` berisi:

- `urdf/even_robot.urdf.xacro` — bentuk robot untuk deskripsi ROS dan RViz2.
- `models/even_robot/model.sdf` — model fisika dan sensor robot di Gazebo.
- `worlds/empty.sdf` — world dengan lantai, obstacle, dan model robot.
- `launch/rviz.launch.py` — menjalankan robot state publisher, GUI joint state, dan RViz2.
- `launch/simulation.launch.py` — menjalankan Gazebo Sim.
- `scripts/teleop_wasd.py` — teleop WASD dengan interlock ultrasonic depan.

## 8. Urutan belajar yang disarankan

1. Jalankan simulasi dan kenali bentuk robot, sumbu maju, roda, sensor, serta obstacle.
2. Coba WASD dan amati efek perintah pada gerak robot.
3. Baca topic IMU, ultrasonic, dan odometri dengan `gz topic`.
4. Pelajari ESP32 GPIO, PWM, catu daya, dan wiring L298N sebelum menyambungkan motor.
5. Uji setiap motor pada PWM rendah dan pastikan arah putar benar.
6. Tambahkan komunikasi Wi-Fi/micro-ROS setelah kendali motor lokal stabil.
7. Implementasikan interlock sensor di firmware ESP32 agar berhenti tidak bergantung pada komputer remote.

## Glosarium singkat

| Istilah | Arti |
| --- | --- |
| IMU | Sensor yang mengukur percepatan dan kecepatan sudut. |
| Yaw | Sudut hadap robot pada bidang lantai. |
| PWM | Sinyal untuk mengatur daya rata-rata motor. |
| H-bridge | Rangkaian driver untuk membalik arah arus motor. |
| Encoder | Sensor putaran roda/motor untuk menghitung kecepatan atau jarak. |
| Odometri | Perkiraan gerak dan posisi dari sensor gerak, umumnya encoder roda. |
| Interlock | Aturan yang menolak atau menghentikan perintah saat kondisi tertentu terjadi. |
| Drift | Kesalahan estimasi yang makin besar seiring waktu. |
