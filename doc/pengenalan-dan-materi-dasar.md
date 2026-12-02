# Pengenalan dan Materi Dasar Robot Mobile

Materi ini adalah bacaan pertama sebelum menyentuh hardware. Isinya konsep-konsep yang dipakai di seluruh proyek: cara robot beroda bergerak, peran tiap komponen, dan istilah ROS 2 yang akan sering muncul.

## 1. Robot mobile dan differential drive

Robot mobile adalah robot yang bisa berpindah tempat, dalam proyek ini dengan roda. Robot kita punya empat roda tanpa setir. Arah gerak diatur dari selisih kecepatan sisi kiri dan sisi kanan:

- kedua sisi sama cepat → robot lurus,
- kanan lebih cepat dari kiri → membelok ke kiri,
- satu sisi maju dan sisi lain mundur sama cepat → berputar di tempat.

Dua roda di satu sisi selalu diberi perintah yang sama, jadi untuk perhitungan robot ini cukup dianggap punya dua "roda": kiri dan kanan.

## 2. Alur sistem

```text
Operator ── Wi-Fi ──► ESP32 ── PWM + arah ──► L298N ──► motor kiri & kanan
                       ▲
                       ├── IMU (I²C): seberapa cepat robot berputar
                       └── Ultrasonic: jarak ke benda di depan
```

ESP32 menentukan apa yang harus dilakukan motor, tetapi tidak mengalirkan arusnya. Arus motor datang dari baterai lewat L298N. Sensor memberi tahu ESP32 kondisi robot dan sekitarnya, sehingga ESP32 bisa menolak perintah yang berbahaya, misalnya terus maju padahal ada tembok 30 cm di depan.

## 3. Komponen

### ESP32
Mikrokontroler dengan Wi-Fi dan banyak pin GPIO. Di sini ia menerima perintah, mengatur pin arah dan PWM, dan membaca sensor. Logika berhenti dibuat di ESP32 sendiri supaya robot tetap aman walaupun koneksi putus.

### Motor DC dan roda
Motor DC mengubah listrik menjadi putaran. Arah putar ditentukan polaritas tegangan, kecepatannya oleh daya yang diterima. Dua motor yang tampak identik pun jarang sama persis, sehingga dengan PWM yang sama robot sering sedikit melenceng.

### Driver L298N
L298N berisi dua H-bridge, yaitu rangkaian yang bisa membalik polaritas motor. Satu modul punya dua kanal. Proyek ini memakai dua modul sehingga tiap motor mendapat satu kanal. L298N hanya saklar daya: ia tidak mengukur kecepatan dan bukan pengendali PID. Chip ini juga membuang sebagian tegangan sebagai panas, jadi motor menerima tegangan lebih rendah dari baterai, dan modul bisa menjadi panas bila arusnya besar.

### IMU
IMU berisi gyroscope (kecepatan sudut) dan accelerometer (percepatan). Dari gyro bisa dihitung perubahan arah hadap robot (yaw), tetapi bias kecil pada gyro menumpuk seiring waktu sehingga hasilnya drift. Accelerometer tidak bisa dipakai untuk mencari posisi karena integrasi dua kali membuat kesalahan membesar sangat cepat. Untuk posisi, robot biasanya menggabungkan IMU dengan encoder roda.

### Sensor ultrasonic
Sensor mengirim gelombang suara dan mengukur waktu pantulannya. Jarak = kecepatan suara × waktu / 2. Hasilnya dipengaruhi sudut dan bahan benda: dinding miring atau kain bisa membuat sensor "tidak melihat" benda. Karena satu sensor menghadap depan, sisi dan belakang robot tidak terpantau.

## 4. Istilah kendali motor

**PWM dan duty cycle.** Pin enable dinyalakan-dimatikan sangat cepat. Duty cycle 30% artinya pin menyala 30% dari tiap siklus, sehingga daya rata-rata motor sekitar 30% dari penuh. Ini mengatur daya, bukan RPM. Motor juga punya dead zone: di bawah PWM tertentu ia tidak berputar sama sekali karena belum cukup kuat melawan gesekan gearbox.

**Open-loop dan closed-loop.** Open-loop memberi perintah tanpa mengecek hasil, dan itulah kondisi robot ini karena belum ada encoder. Closed-loop mengukur hasil, membandingkannya dengan target, dan mengoreksi selisihnya (PID kecepatan memerlukan encoder). IMU tetap berguna tanpa encoder untuk menjaga arah hadap, tetapi itu koreksi arah, bukan kendali kecepatan.

## 5. ROS 2 dan micro-ROS

ROS 2 membagi program robot menjadi bagian-bagian kecil yang saling bertukar data:

- **Node**: satu program, misalnya teleop atau pembaca sensor.
- **Topic**: kanal data bernama, misalnya `/cmd_vel`.
- **Publisher / subscriber**: pengirim dan penerima pesan pada topic.
- **Message**: format datanya. Perintah gerak memakai `Twist` (`linear.x` untuk maju-mundur, `angular.z` untuk putar).

micro-ROS adalah versi ringan yang bisa berjalan di ESP32. ESP32 menjalankan client, dan micro-ROS Agent di komputer meneruskan pesannya ke jaringan ROS 2 lewat Wi-Fi (UDP). Wi-Fi hanya pembawa pesan; logika berhenti darurat tetap harus ada di ESP32.

Saat ini firmware ESP32 berupa prototipe dan belum dikompilasi pada board fisik. Bridge Gazebo ke ROS (`ros_gz`) belum terpasang, sehingga teleop simulasi membaca Gazebo Transport langsung. Perbandingan Wi-Fi dan BLE ada di [koneksi-wireless.md](koneksi-wireless.md).

## 6. Gazebo Sim dan RViz2

- **Gazebo Sim** adalah simulator fisika: gerak, tabrakan, sensor, dan obstacle.
- **URDF/Xacro** adalah file deskripsi bentuk robot (link dan joint) untuk ROS dan RViz2.
- **RViz2** hanya menampilkan data ROS (model, TF, topic). Tidak ada fisika.
- **Odometri** adalah perkiraan posisi dari gerak roda. Di simulasi ia dihitung plugin differential drive Gazebo.

Karena bridge belum ada, model di RViz2 belum mengikuti posisi robot di Gazebo. Untuk melihat robot bergerak, pakai jendela Gazebo.

## 7. Isi workspace

Paket `even_robot_description` berisi:

- `urdf/even_robot.urdf.xacro`: bentuk robot untuk RViz2.
- `models/even_robot/model.sdf`: model fisika dan sensor untuk Gazebo.
- `worlds/empty.sdf`: lantai, labirin, dan robot.
- `launch/rviz.launch.py`: menjalankan RViz2 dan state publisher.
- `launch/simulation.launch.py`: menjalankan Gazebo Sim.
- `scripts/teleop_wasd.py`: kendali keyboard dengan pengaman ultrasonic.

## 8. Urutan belajar

1. Jalankan simulasi, kenali sumbu depan, roda, sensor, dan obstacle.
2. Coba WASD dan amati gerak robot.
3. Baca topic IMU, ultrasonic, dan odometri dengan `gz topic`.
4. Pelajari GPIO, PWM, catu daya, dan wiring L298N sebelum menyentuh motor.
5. Uji tiap motor pada PWM rendah dan pastikan arah putarnya benar.
6. Tambahkan Wi-Fi dan micro-ROS setelah kendali motor lokal stabil.
7. Uji pengaman jarak dan timeout langsung di ESP32.

## Glosarium

| Istilah | Arti |
| --- | --- |
| IMU | Sensor percepatan dan kecepatan sudut. |
| Yaw | Sudut hadap robot pada bidang lantai. |
| PWM | Cara mengatur daya rata-rata dengan menyalakan-mematikan sinyal. |
| H-bridge | Rangkaian yang bisa membalik arah arus motor. |
| Dead zone | Rentang PWM kecil yang belum cukup memutar motor. |
| Encoder | Sensor putaran roda atau motor. |
| Odometri | Perkiraan gerak dan posisi, biasanya dari encoder roda. |
| Interlock | Aturan yang menahan aksi bila syarat tertentu terjadi. |
| Drift | Kesalahan estimasi yang membesar seiring waktu. |
