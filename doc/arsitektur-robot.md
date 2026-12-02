# Arsitektur Robot Mobile

## Tujuan

Workspace ini berisi tahap awal simulasi robot mobile berpenggerak empat roda. Target perangkat kerasnya adalah ESP32, motor DC melalui driver L298N, satu IMU MPU, dan satu sensor ultrasonic yang menghadap ke depan. Kendali nirkabel dan micro-ROS menjadi tahap integrasi perangkat keras berikutnya.

## Komponen dan peran

| Komponen | Peran |
| --- | --- |
| ESP32 | Menerima perintah kendali dan mengatur pin arah serta PWM motor. |
| L298N | Mengubah sinyal arah dan PWM dari ESP32 menjadi kendali daya motor DC. |
| IMU MPU | Mengukur percepatan dan kecepatan sudut; terutama dipakai untuk orientasi dan perubahan arah. |
| Ultrasonic depan | Mengukur jarak ke benda di depan dan menjadi masukan untuk interlock gerak maju. |
| Gazebo Sim | Menguji gerak robot, sensor, dan obstacle di lingkungan simulasi. |
| RViz2 | Menampilkan model URDF dan TF robot. Pada setup sekarang tampilannya belum mengikuti pose Gazebo secara langsung. |

## Alur kendali simulasi saat ini

```text
Keyboard WASD
    ├── perintah maju/mundur/belok
    └── interlock berdasarkan ultrasonic depan
              ↓
       Gazebo Transport
              ↓
       DiffDrive Gazebo
              ↓
        Robot di Gazebo
```

Node WASD menerbitkan perintah aman ke `/safe_cmd_vel`. Plugin DiffDrive mengubahnya menjadi gerak roda simulasi. Jika jarak depan 0,55 m atau kurang, atau pembacaan sensor hilang/kedaluwarsa, perintah maju diubah menjadi berhenti. Mundur dan belok tetap diperbolehkan karena robot hanya memiliki satu sensor jarak yang menghadap ke depan.

## Alur perangkat keras yang direncanakan

```text
Remote / aplikasi
       ↓ Wi-Fi
micro-ROS agent ↔ ESP32
                   ├── PWM + pin arah → L298N → empat motor
                   ├── I2C ← IMU MPU
                   └── GPIO trigger/echo ↔ ultrasonic
```

Protokol, pin ESP32, bentuk pesan micro-ROS, dan model kendali perangkat keras belum ditetapkan di workspace ini. Skema tersebut adalah rancangan awal, bukan konfigurasi pin siap rakit.

## Batasan keselamatan

Interlock yang ada merupakan perilaku pada node teleop simulasi. Satu sensor depan tidak mendeteksi rintangan di sisi atau belakang robot. Untuk perangkat keras, keputusan berhenti harus dijalankan juga pada ESP32 dan perlu penanganan timeout sensor, batas jarak sensor, serta tombol berhenti yang sesuai.
