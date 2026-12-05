# CyCierge

CyCierge is a door-access and monitoring system for rented rooms. Each room has a relay-driven door lock, a battery monitor, a door-sensor input and an ESP32-CAM live camera. A Raspberry Pi hosts the database and web back end. Tenants use a web app, the landlord/admin uses a Raspberry Pi dashboard and an Android app.

This repository holds the complete source code for the system described in our paper.

> **Paper:** CYCIERGE: A LOCAL-FIRST MOBILE-CONTROLLED ACCESS AND
VISITOR MONITORING SYSTEM FOR SERVICED APARTMENTS USING
ESP32-CAM AND RASPBERRY PI 5 <!-- TODO: full title, authors, institution, year, DOI/URL -->
> 
>**Authors:** Aguinaldo, Christian G., Pascua, Christian Andrei, Samson, Antonio Joaquin O., Suarez, Joash T.
> 
> **Citation:** <!-- TODO: paste the BibTeX or APA entry here once the paper is final -->

## How the system fits together

```
 Tenant browser ──┐                                    ┌── ESP32-CAM (MJPEG stream, one per room)
 Android admin ───┼──► Raspberry Pi: Apache + PHP + MySQL ◄──┤
 Pi dashboard ────┘        (php/cycierge)                     └── ESP32 ◄─serial─► Arduino Nano
 (Tkinter, local)                                                    (HTTP poll/post)  relay, battery, door sensor
```

1. The **ESP32** (`firmware/ESP32/FINAL_ESP`) polls `user/getdata.php` on the Pi over HTTP. When a room's unlock flag is set it sends `1` over serial to the **Arduino Nano**.
2. The **Nano** (`firmware/nano`) pulses the relay for one second to release the lock. Once per second it reports battery percentage (voltage divider on `A6`, converted with a voltage-to-percent table) and the IR door-sensor state back to the ESP32, which posts them to the Pi (`updatedata.php`, `updatelock.php`).
3. The **ESP32-CAM** boards serve a live MJPEG stream and a single-frame snapshot. The Pi proxies snapshots through `cam.php` so cameras are only visible to a logged-in tenant (their own room) or the admin.
4. The **Pi** stores tenants, stays, logs and daily records in MySQL and exposes a tenant web app (`php/cycierge/user`), an admin web app and JSON API (`php/cycierge/admin`).
5. The **Pi dashboard** (`raspberry-pi/Main.py`, Tkinter) shows both rooms at once with live camera, door state, battery, activity log, recordings and the administrative report.
6. The **Android admin app** (`android-admin`) talks to the same admin API. It prefers the LAN address when on the Pi's network and falls back to a Tailscale Funnel URL elsewhere.

## Repository layout

| Folder | What it contains |
|---|---|
| `firmware/nano` | Arduino Nano: relay, battery voltage, IR door sensor |
| `firmware/ESP32/FINAL_ESP` | ESP32 (non-camera): Wi-Fi bridge between the Pi and the Nano |
| `firmware/ESP32CAM*` | ESP32-CAM streaming sketches (see "Camera sketches" below) |
| `php/cycierge` | Web back end: tenant app (`user/`), admin app and JSON API (`admin/`), shared libraries |
| `raspberry-pi` | Tkinter dashboard, theme, report view, launcher scripts |
| `android-admin` | Native Android admin app (Kotlin, Jetpack Compose) |
| `tools/deploy.sh` | Pulls the repo on the Pi and copies the web and dashboard files into place |
| `docs/screenshots` | Screenshots of the interfaces |
| `archive/legacy-prototypes` | Early prototypes kept for reference only. Not used by the running system |

## Hardware

- Raspberry Pi 5 (web server, MySQL, dashboard)
- ESP32 board and Arduino Nano per door (serial link 9600 baud: ESP32 GPIO 26/27 ↔ Nano D3/D4)
- Relay module and electric lock <!-- TODO: exact lock and relay model -->
- IR sensor on Nano `A4`, relay on `A5`, battery divider on `A6` (R1 = 30 kΩ, R2 = 7.5 kΩ)
- AI-Thinker ESP32-CAM, one per room
- 4S LiPo Battery pack

Per-door calibration is in `firmware/nano/nano.ino` (`CAL` constant, with the values used for door 1 and door 2).

## Setup

### 1. Database and web back end (Raspberry Pi)

1. Install Apache, PHP (with `mysqli`) and MariaDB/MySQL.
2. Create the database and tables. See [`database/`](database/README.md).
3. Copy `php/cycierge/config.example.php` to `/etc/cycierge/config.php` (outside the web root) and fill in the database credentials and the admin password hash. Generate the hash with:
   ```
   php -r 'echo password_hash("yourpass", PASSWORD_DEFAULT);'
   ```
4. Copy `php/cycierge/` to `/var/www/html/cycierge/` (or run `tools/deploy.sh`, which does this and also installs the dashboard).

### 2. Firmware

Open each sketch in the Arduino IDE. In every sketch folder that has a `secrets.h.example`, copy it to `secrets.h` and enter your Wi-Fi name and password. `secrets.h` is git-ignored.

| Sketch | Board setting |
|---|---|
| `nano.ino` | Arduino Nano, libraries: ArduinoJson |
| `FINAL_ESP.ino` | ESP32 board, libraries: ArduinoJson. Set `ipVar` to the Pi's IP and `roomID` to `1` or `2` |
| `ESP32CAM*` | AI Thinker ESP32-CAM, partition scheme "Huge APP". To flash: tie GPIO0 to GND, press reset, upload, then release GPIO0 and reset |

Static IP plan used in the sketches (last octet, 192.168.0.x): room 1 → 111 / 112 / 113, room 2 → 121 / 122 / 123, for tenant / Pi / admin respectively.

**Camera sketches.** The folder contains several ESP32-CAM versions from our development. ESP32CAM-NEW is the final version; the others are earlier iterations

### 3. Pi dashboard

```
pip install opencv-python pillow requests tkcalendar tkVideoPlayer
python3 raspberry-pi/Main.py
```

Settings are read from environment variables: `CYCIERGE_BASE` (default `http://localhost/cycierge`), `CYCIERGE_CAM1`, `CYCIERGE_CAM2`, `CYCIERGE_VIDEO_DIR`. Recordings are written to `raspberry-pi/VideoCapture/`, which is git-ignored. `raspberry-pi/install_shortcut.sh` creates a desktop launcher.

### 4. Android admin app

See [`android-admin/README.md`](android-admin/README.md). Copy `Config.kt.example` to `Config.kt` and set the Pi's LAN IP and Tailscale URL. `Config.kt` is git-ignored.

## Security notes

- No credentials are stored in this repository. Database and admin credentials live in `/etc/cycierge/config.php` on the Pi, and Wi-Fi credentials in the git-ignored `secrets.h`.
- Tenant and admin passwords are stored as bcrypt hashes. Login attempts are throttled.
- This is a research prototype. It has not had an independent security audit and should not protect real premises without further hardening.

## License

<!-- TODO: choose a license (for example MIT, Apache-2.0, or CC BY 4.0 for the documentation) and add a LICENSE file. Check your school's policy on student work first. -->
