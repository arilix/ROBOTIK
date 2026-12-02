# Koneksi: USB Serial, Wi-Fi, atau BLE?

## Pilihan utama: USB Serial

Firmware utama memakai micro-ROS lewat USB Serial 115200 baud. Kabel USB sekaligus menyuplai 5 V ke ESP32, jadi pengaturannya paling sederhana dan paling stabil untuk belajar.

```text
Laptop (WSL 2 + micro-ROS Agent) ⇄ USB Serial 115200 ⇄ ESP32
```

Di Windows, USB harus diteruskan ke WSL 2 dengan `usbipd-win`; langkahnya ada di [panduan-menjalankan-robot.md](panduan-menjalankan-robot.md). Agent dijalankan dengan `micro_ros_agent serial --dev /dev/ttyUSB0 -b 115200`.

Kekurangannya jelas: robot terikat kabel sepanjang kabel USB.

## Wi-Fi (varian lanjutan)

Untuk robot tanpa kabel, micro-ROS bisa memakai UDP lewat Wi-Fi. Varian firmware lanjutan ([firmware/lanjutan/esp32_robot](../firmware/lanjutan/esp32_robot/README.md)) memakai cara ini, dengan IP komputer agent dan port di `secrets.h`. Syaratnya:

- ESP32 dan laptop berada di jaringan yang bisa saling menjangkau (hindari Wi-Fi guest atau client isolation).
- UDP port 8888 terbuka.
- IP laptop tetap, atau `secrets.h` diperbarui bila berubah.
- Catu daya bukan dari USB (lihat Mode 2 di [wiring](wiring-esp32-l298n.md)).

Wi-Fi bisa lambat atau putus, jadi timeout perintah di ESP32 wajib ada (varian lanjutan memakai 500 ms, sama seperti firmware utama).

## BLE

BLE cocok untuk remote sederhana jarak dekat, misalnya ponsel mengirim tombol maju, mundur, kiri, kanan tanpa laptop ROS 2. Namun BLE tidak langsung menggantikan micro-ROS: protokol GATT untuk perintah dan telemetri harus dirancang sendiri, dan aplikasi pengirimnya juga harus memakai protokol yang sama. Belum ada implementasi BLE di repositori ini.

## Perbandingan

| Aspek | USB Serial (utama) | Wi-Fi + micro-ROS (lanjutan) | BLE |
| --- | --- | --- | --- |
| Integrasi ROS 2 | Langsung lewat Agent | Langsung lewat Agent | Butuh gateway/protokol sendiri |
| Gerak bebas | Tidak, terikat kabel | Ya | Ya |
| Kestabilan | Tinggi | Bergantung jaringan | Bergantung jarak |
| Daya ESP32 | Dari USB | Baterai + buck converter | Baterai |
| Status | Dipakai | Tersedia sebagai varian | Belum ada |

## Keselamatan

Apa pun koneksinya, robot harus berhenti sendiri bila perintah terputus. Firmware utama menghentikan motor setelah 500 ms tanpa `/cmd_vel`. Pastikan dua sumber perintah (misalnya teleop dan penghindar rintangan) tidak berjalan bersamaan.
