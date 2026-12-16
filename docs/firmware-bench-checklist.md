# Firmware bench checklist

The firmware is written and its logic is tested on the PC. These checks need the real hardware.
Work through them in order. Commands run from the repo root; `COMx` is the SuperMini's USB port
(see Device Manager), `.venv/Scripts/python` is the project's Python.

Build and flash:

```
.venv/Scripts/python firmware/tools/fw.py compile
.venv/Scripts/python firmware/tools/fw.py upload --port COMx       # first time: over USB
.venv/Scripts/python firmware/tools/fw.py monitor --port COMx      # serial log, 115200
```

After the first USB flash you can upload over WiFi: `fw.py upload --ip 192.168.4.1` (joined to the
clock's setup WiFi) or its home-network IP. With LEDs connected, power the clock from its USB-C
supply; if only the PC's USB powers it, build with `--dev-cap` (LEDs capped at 0.4 A).

## 1. Perfboard basics (no LEDs needed)

- [ ] Flash over USB, open the monitor. Expect `wordclock 0.1.0, boot 1, reset: power on` and a line
      `setup WiFi "Wordclock", password xxxxxxxxxx`. **Write the password on the label.** It must be the
      same after a restart.
- [ ] With a new DS3231: `time not valid` every 10 s. (Set the time in section 2.)
- [ ] Lux changes when you cover the sensor hole; unplug the BH1750: `BH1750 not answering`; plug it back: `answering`.
- [ ] Hold the button 3 s and release: `button: restart`, the board restarts.
- [ ] Hold it 10 s: `button: release now for a factory reset`; release: it restarts, the password is unchanged.

## 2. Setup WiFi and page

- [ ] On a phone, join the WiFi `Wordclock` with the password from section 1. The page should open by
      itself (or open `http://192.168.4.1`).
- [ ] **Set the time while the phone is on US time:** tap "Set time from this phone". The page and the
      serial log must show the correct **German** time (CET in winter), and "set by a phone".
- [ ] Change every display setting, Save, restart the clock (button 3 s): the settings stuck.
- [ ] Open "Log": the boot and settings events are listed.
- [ ] **Range test:** walk away with the phone and note where the page stops loading. The firmware
      starts at 8.5 dBm (`WIFI_TX_POWER` in `firmware/wordclock/src/app/config.h`); if the range is too
      short, try `WIFI_POWER_11dBm` or higher, rebuild, repeat, and keep the best working value.

## 3. Home WiFi and internet time

- [ ] Make a phone hotspot named `Test Netz äöü` with the password `a&b=c+d#e%f 1`. On the page: "Find
      networks", pick it, type the password, Join. Within a minute the page shows it connected with an
      IP, and the log shows `time set by internet`.
- [ ] Turn the hotspot off: the log says `home WiFi lost`; a second phone on the setup WiFi can still
      use the page smoothly (the clock retries the home WiFi only every 5 minutes after the first tries).
- [ ] Join your real WiFi. `http://wordclock.local` opens the page from a laptop on the same network
      (Android phones may need the IP shown on the page instead).
