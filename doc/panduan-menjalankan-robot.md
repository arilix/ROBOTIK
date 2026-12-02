# Panduan Menjalankan Robot

Urutan lengkap dari upload firmware sampai robot menghindar rintangan. Asumsi: wiring sudah sesuai [wiring-esp32-l298n.md](wiring-esp32-l298n.md) (Mode 1, USB tercolok) dan roda terangkat saat uji awal.

## 1. Uji motor dan sensor tanpa ROS

Upload `firmware/robot_test/robot_test.ino`, buka Serial Monitor 115200 baud. Robot akan bergerak maju, mundur, putar kiri, putar kanan, lalu mencetak jarak. Pastikan:

- saat MAJU keempat roda maju serentak (tukar dua kabel motor yang terbalik),
- saat PUTAR KIRI sisi kiri mundur dan sisi kanan maju,
- jarak yang tercetak mendekati hasil penggaris.

## 2. Upload firmware micro-ROS

Arduino IDE: buka `firmware/mobile_robot_ros/mobile_robot_ros.ino`, board **ESP32 Dev Module**, Partition Scheme **Huge APP**, pilih port, Upload. Atau lewat CLI (lihat [firmware-esp32.md](firmware-esp32.md)).

## 3. Teruskan USB ke WSL 2 (Windows)

PowerShell sebagai Administrator:

```powershell
usbipd list
usbipd bind --busid 1-4
usbipd attach --wsl --busid 1-4
```

Ganti `1-4` dengan BUSID ESP32. Verifikasi di WSL: `ls /dev/ttyUSB*`.

## 4. Build node dan jalankan

```bash
source /opt/ros/humble/setup.bash
cd ~/even-robot
colcon build --packages-select ultrasonic_mobile_robot
source install/setup.bash
```

Terminal 1, micro-ROS Agent:

```bash
ros2 run micro_ros_agent micro_ros_agent serial --dev /dev/ttyUSB0 -b 115200
```

Tekan EN/RST pada ESP32 sampai Agent menampilkan "session established". Agent harus jalan lebih dulu sebelum ESP32 di-reset.

Terminal 2, penghindar rintangan:

```bash
source /opt/ros/humble/setup.bash && source ~/even-robot/install/setup.bash
ros2 run ultrasonic_mobile_robot obstacle_avoider
```

Keluaran normal:

```text
[INFO] Obstacle Avoider aktif. Threshold: 25.0 cm
[INFO] Bebas @ 88.7 cm - maju
[INFO] Rintangan @ 22.7 cm - mundur+belok
```

Ambang bisa diubah: `--ros-args -p jarak_aman_cm:=35.0`.

## 5. Teleop manual (opsional)

Matikan `obstacle_avoider` lebih dulu agar dua sumber tidak berebut `/cmd_vel`.

```bash
ros2 run teleop_twist_keyboard teleop_twist_keyboard
```

`i` / `,` maju / mundur, `j` / `l` putar kiri / kanan, `k` berhenti. Teleop memakai skala m/s dan rad/s (mulai 0,5 dan 1,0), sedangkan firmware memotong ke −1…1, jadi turunkan kecepatan dengan `z`.

## 6. Monitor

```bash
ros2 node list
ros2 topic list
ros2 topic echo /ultrasonic_distance
ros2 topic echo /cmd_vel
```

## 7. Troubleshooting

**ESP32 tidak terdeteksi di WSL 2**

| Gejala | Solusi |
| --- | --- |
| `/dev/ttyUSB*` kosong | `usbipd attach --wsl --busid <ID>` di PowerShell Administrator. |
| `permission denied: /dev/ttyUSB0` | `sudo usermod -aG dialout $USER`, lalu `wsl --shutdown`. |
| Agent tidak terhubung setelah reset | Pastikan Partition Scheme Huge APP, jalankan Agent lebih dulu. LED GPIO 2 berkedip cepat berarti inisialisasi micro-ROS gagal. |

**Motor dan baterai**

| Gejala | Solusi |
| --- | --- |
| Motor tidak bergerak | Ukur tegangan di VM L298N; cek jumper ENA/ENB dilepas dan ground bersama. |
| Satu roda terbalik | Tukar dua kabel motor itu. |
| Motor lemah saat baterai turun | Naikkan `V_MIN` (90–100) atau isi ulang baterai. |
| Motor terlalu cepat atau panas | Turunkan `V_MAX` ke 130–150, terutama pada 3S. |
| Belok kiri padahal harusnya kanan | Tukar sisi kiri (OUT1/2) dengan kanan (OUT3/4), atau periksa IN1–IN4. |

**Build ROS 2**

| Gejala | Solusi |
| --- | --- |
| Error `AMENT_TRACE_SETUP_FILES` | Jangan pakai `set -u` sebelum `source /opt/ros/humble/setup.bash`. |
| Gazebo/RViz2 crash di WSL | `LIBGL_ALWAYS_SOFTWARE=1 QT_QPA_PLATFORM=xcb`. |
