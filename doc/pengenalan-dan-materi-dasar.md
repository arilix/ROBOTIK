# Pengenalan dan Materi Dasar Robot Mobile

Bacaan pertama sebelum menyentuh hardware. Isinya konsep yang dipakai di seluruh proyek: cara robot beroda bergerak, peran tiap komponen, dan istilah ROS 2 yang sering muncul. Robot yang dibahas adalah robot 4 roda dengan ESP32, satu L298N, satu sensor HC-SR04, dan micro-ROS lewat USB Serial.

## 1. Robot mobile dan differential drive

Robot mobile adalah robot yang bisa berpindah tempat, di sini dengan roda. Robot kita punya empat roda tanpa setir. Arah gerak diatur dari selisih kecepatan sisi kiri dan kanan:

- kedua sisi sama cepat → lurus,
- kanan lebih cepat dari kiri → membelok ke kiri,
- satu sisi maju dan sisi lain mundur sama cepat → berputar di tempat.

Dua roda di satu sisi selalu diberi perintah yang sama, jadi untuk perhitungan robot ini cukup dianggap punya dua "roda": kiri dan kanan.

## 2. Alur sistem

```text
Laptop (ROS 2 + micro-ROS Agent + obstacle_avoider)
     ▲ /ultrasonic_distance (cm)        │ /cmd_vel (Twist)
     │          USB Serial 115200       ▼
                    ESP32
        ┌────────────┴────────────┐
   TRIG/ECHO                PWM + arah
        │                         │
     HC-SR04                   L298N ─► 2 motor kiri + 2 motor kanan
```

ESP32 menentukan apa yang harus dilakukan motor, tetapi tidak mengalirkan arusnya; arus datang dari baterai lewat L298N. Sensor memberi tahu seberapa jauh benda di depan, dan node di laptop memutuskan maju atau menghindar.

## 3. Komponen

**ESP32 DevKit V1.** Mikrokontroler dengan banyak GPIO dan PWM. Di sini ia membaca sensor, menerima `/cmd_vel`, dan mengatur pin L298N. Logikanya 3,3 V.

**Motor DC.** Mengubah listrik menjadi putaran. Arah ditentukan polaritas tegangan, kecepatan oleh daya yang diterima. Dua motor yang tampak identik pun jarang sama persis, sehingga dengan PWM sama robot sering sedikit melenceng.

**L298N.** Berisi dua H-bridge (rangkaian pembalik polaritas motor), yaitu kanal A dan B. Robot ini memparalelkan dua motor per kanal: kanal A untuk sisi kiri, kanal B untuk sisi kanan. L298N hanya saklar daya, bukan pengendali PID, dan menjatuhkan sekitar 1–2 V sebagai panas.

**HC-SR04.** Mengirim gelombang ultrasonik dan mengukur waktu pantulannya: jarak = kecepatan suara × waktu / 2. Sudut dan bahan benda memengaruhi hasil, dan satu sensor depan tidak melihat samping maupun belakang.

**Baterai Li-Ion pack.** 2S (7,4–8,4 V) atau 3S (11,1–12,6 V). Pilihan ini menentukan `V_MAX` di firmware.

## 4. Kendali motor

**PWM dan duty cycle.** Pin enable dinyalakan-dimatikan sangat cepat. Duty 30% berarti menyala 30% dari tiap siklus, sehingga daya rata-rata sekitar 30%. Ini mengatur daya, bukan RPM. Motor juga punya dead zone: di bawah PWM tertentu ia tidak berputar karena belum cukup kuat melawan gesekan gearbox. Firmware menanganinya dengan `V_MIN = 80`.

**Mixing.** Perintah `lin` (maju) dan `ang` (putar) digabung menjadi perintah tiap sisi: `vL = lin − ang`, `vR = lin + ang`, masing-masing dipotong ke −1…1. Pada firmware ini `lin` dan `ang` ternormalisasi, bukan m/s dan rad/s.

**Open-loop.** Tanpa encoder, ESP32 tidak tahu RPM sebenarnya. PID kecepatan butuh pengukuran itu, jadi belum bisa dipakai.

## 5. ROS 2 dan micro-ROS

- **Node:** satu program, misalnya `obstacle_avoider`.
- **Topic:** kanal data bernama, misalnya `/cmd_vel`.
- **Publisher / subscriber:** pengirim dan penerima pesan.
- **Message:** format data; perintah gerak memakai `Twist` (`linear.x`, `angular.z`).

micro-ROS adalah versi ringan yang berjalan di ESP32. ESP32 menjalankan client, dan micro-ROS Agent di laptop meneruskan pesannya ke ROS 2. Modul ini memakai USB Serial 115200 baud, yang lebih sederhana dan stabil daripada Wi-Fi.

## 6. Isi repositori

- `firmware/robot_test/` — uji motor dan sensor tanpa ROS.
- `firmware/mobile_robot_ros/` — firmware micro-ROS (Kode 6.1).
- `src/ultrasonic_mobile_robot/` — node `obstacle_avoider` (Kode 7.1).
- `firmware/lanjutan/esp32_robot/` — varian lanjutan: Wi-Fi, 2 L298N, IMU.
- `src/even_robot_description/` — simulasi Gazebo dan URDF (lanjutan).

## 7. Urutan belajar

1. Pahami wiring dan aturan daya ([wiring](wiring-esp32-l298n.md)).
2. Rakit, lalu uji motor dan sensor dengan `robot_test` tanpa ROS.
3. Upload firmware micro-ROS dan jalankan Agent ([panduan menjalankan](panduan-menjalankan-robot.md)).
4. Jalankan `obstacle_avoider` dan catat hasil ujinya.
5. Lanjut ke bahan tambahan: IMU, firmware Wi-Fi, simulasi Gazebo.

## Glosarium

| Istilah | Arti |
| --- | --- |
| PWM | Cara mengatur daya rata-rata dengan menyalakan-mematikan sinyal. |
| Duty cycle | Persentase waktu sinyal PWM aktif dalam satu siklus. |
| H-bridge | Rangkaian yang bisa membalik arah arus motor. |
| Dead zone | Rentang PWM kecil yang belum memutar motor. |
| Mixing | Menggabungkan perintah maju dan putar menjadi perintah kiri dan kanan. |
| Open-loop | Kendali tanpa mengukur hasil. |
| Watchdog | Pengaman yang menghentikan motor bila perintah tidak datang dalam batas waktu. |
| Encoder | Sensor putaran roda atau motor. |
| IMU | Sensor percepatan dan kecepatan sudut (lanjutan). |
