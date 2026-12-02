# Koneksi Wireless: Wi-Fi atau BLE?

## Pilihan saat ini: Wi-Fi

Firmware prototipe memakai micro-ROS melalui UDP di Wi-Fi. Pilihan ini mengikuti rancangan awal yang ingin menghubungkan ESP32 ke ROS 2, sehingga komputer dapat mengirim `/cmd_vel` dan menerima topic sensor melalui micro-ROS Agent.

Alurnya:

```text
Komputer ROS 2 ⇄ Wi-Fi/UDP ⇄ ESP32 dengan micro-ROS
     │                              ├── PWM/arah → L298N → motor
     └── micro-ROS Agent             ├── IMU MPU
                                    └── ultrasonic
```

ESP32 dan komputer harus dapat saling menjangkau melalui jaringan. Firmware saat ini memakai IP komputer agent dan port UDP yang ditentukan di `firmware/esp32/secrets.h`.

## Kapan Wi-Fi sesuai?

- Kendali akan memakai ROS 2 dan topic seperti `/cmd_vel`.
- Komputer perlu menerima data IMU dan ultrasonic.
- Robot akan dikembangkan untuk teleop, logging, visualisasi, atau integrasi ROS lain.
- Jaringan Wi-Fi tersedia dan dapat menghubungkan ESP32 dengan komputer agent.

## Kapan BLE sesuai?

BLE cocok untuk kendali jarak dekat dan sederhana, misalnya ponsel mengirim tombol maju, mundur, kiri, dan kanan tanpa komputer ROS 2. BLE dapat mengurangi ketergantungan pada access point/router.

Namun BLE tidak otomatis menggantikan transport micro-ROS UDP dalam firmware ini. Jika memilih BLE, perlu dibuat protokol BLE, misalnya layanan GATT dengan karakteristik untuk perintah dan telemetry. Firmware perlu membaca karakteristik tersebut, menerjemahkannya menjadi kendali motor, dan mengirim data sensor kembali melalui BLE. Aplikasi ponsel atau program komputer juga harus memakai protokol yang sama.

## Perbandingan ringkas

| Aspek | Wi-Fi + micro-ROS (sekarang) | BLE (alternatif) |
| --- | --- | --- |
| Integrasi ROS 2 | Langsung melalui micro-ROS Agent | Perlu gateway/protokol BLE tersendiri |
| Perintah | ROS topic, misalnya `/cmd_vel` | Karakteristik/command BLE yang dirancang sendiri |
| Telemetry sensor | Dapat diterbitkan sebagai ROS topic | Harus dikemas dan ditafsirkan oleh aplikasi BLE |
| Infrastruktur | Jaringan Wi-Fi yang dapat menjangkau agent | Koneksi BLE langsung ke ponsel/host |
| Cocok untuk | Robot yang dikembangkan dalam ekosistem ROS | Remote sederhana jarak dekat |

## Catatan keselamatan

Apa pun koneksi yang dipilih, kendali berhenti dasar sebaiknya berjalan lokal di ESP32. Firmware prototipe Wi-Fi saat ini menghentikan motor setelah 500 ms tanpa perintah dan memblokir gerak maju ketika ultrasonic depan dekat atau datanya kedaluwarsa. BLE tidak menggantikan kebutuhan timeout atau interlock lokal tersebut.

## Jika ingin beralih ke BLE

Perubahan utamanya adalah mengganti transport micro-ROS UDP dengan program BLE GATT atau membuat gateway BLE-ke-ROS 2. Tentukan format perintah, batas kecepatan, timeout koneksi, dan format telemetry sebelum mengubah firmware. Koneksi BLE untuk remote sederhana dan koneksi Wi-Fi micro-ROS dapat juga dibuat sebagai mode terpisah, tetapi perlu diuji agar keduanya tidak mengirim perintah motor bersamaan.
