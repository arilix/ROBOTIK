# Koneksi Wireless: Wi-Fi atau BLE?

## Pilihan sekarang: Wi-Fi dengan micro-ROS

Firmware prototipe memakai micro-ROS lewat UDP di Wi-Fi. Alasannya sederhana: tujuan proyek adalah menyambungkan ESP32 ke ROS 2, sehingga komputer bisa mengirim `/cmd_vel` dan menerima data sensor sebagai topic biasa lewat micro-ROS Agent.

```text
Komputer ROS 2 + Agent ⇄ Wi-Fi/UDP ⇄ ESP32 ── motor, IMU, ultrasonic
```

IP komputer agent dan port UDP diatur di `firmware/esp32/secrets.h`. ESP32 dan komputer harus berada di jaringan yang bisa saling menjangkau. Jaringan guest atau access point dengan client isolation biasanya memblokir ini.

## Kapan Wi-Fi cocok

- Kendali dan data memakai ROS 2 (`/cmd_vel`, `/imu/data`, dan sebagainya).
- Komputer perlu logging, visualisasi, atau teleop.
- Jaringan Wi-Fi tersedia.

## Kapan BLE cocok

BLE cocok untuk remote sederhana jarak dekat, misalnya ponsel yang mengirim tombol maju, mundur, kiri, kanan, tanpa router dan tanpa komputer ROS 2.

Namun BLE tidak bisa langsung menggantikan micro-ROS UDP. Anda harus merancang protokolnya sendiri, misalnya layanan GATT dengan satu karakteristik perintah dan satu karakteristik telemetri. Firmware perlu menerjemahkan perintah itu ke motor dan mengirim data sensor balik, dan aplikasi ponsel harus memakai protokol yang sama.

## Perbandingan

| Aspek | Wi-Fi + micro-ROS (sekarang) | BLE |
| --- | --- | --- |
| Integrasi ROS 2 | Langsung lewat micro-ROS Agent | Butuh gateway atau protokol tersendiri |
| Perintah | Topic ROS seperti `/cmd_vel` | Karakteristik BLE rancangan sendiri |
| Data sensor | Terbit sebagai topic ROS | Harus dikemas dan dibaca aplikasi |
| Infrastruktur | Jaringan Wi-Fi ke komputer agent | Koneksi langsung ke ponsel/host |
| Cocok untuk | Pengembangan di ekosistem ROS | Remote sederhana jarak dekat |

## Keselamatan

Apa pun koneksinya, pengaman dasar harus berjalan di ESP32. Firmware Wi-Fi saat ini menghentikan motor setelah 500 ms tanpa perintah, dan memblokir gerak maju saat ultrasonic dekat atau datanya kedaluwarsa. BLE tidak menghapus kebutuhan akan timeout dan pengaman itu.

## Bila ingin beralih ke BLE

Ganti transport micro-ROS dengan layanan BLE GATT, atau buat gateway BLE ke ROS 2. Tentukan dulu format perintah, batas kecepatan, timeout koneksi, dan format telemetri. Kedua mode bisa dibuat berdampingan, tetapi harus diuji supaya tidak ada dua sumber yang mengirim perintah motor sekaligus.
