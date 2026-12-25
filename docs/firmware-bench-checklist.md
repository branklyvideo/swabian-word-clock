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

## 0. Hardware test: solder joints, LEDs and sensors

`fw.py compile --hwtest`, flash it over USB, open the monitor. No WiFi in this build; the LEDs are
capped low, so the PC's USB can power it (a USB 3 port is safer than USB 2).

- [ ] The monitor shows `HARDWARE TEST` and an I2C line with `0x68 DS3231 clock`, `0x57 EEPROM on the
      clock module` and `0x23 BH1750 light sensor`. Missing ones: check that module's terminal.
- [ ] Every 2 s: the DS3231 time, the lux (cover the sensor: it drops) and the DCF77 pin. In the US the
      DCF77 shows no changes; that's normal.
- [ ] The button: `pressed` / `released`; a press skips to the next LED pattern.
- [ ] **Walk:** one LED at a time runs along the whole chain, row 1 left to right, row 2 back, and so
      on, then the four corner dots. The monitor names the row. **Where the walk stops, the data joint
      before that LED is bad** (or that LED is dead).
- [ ] **Rows:** row 1 red, row 2 green, row 3 blue, and so on. Wrong colours on every row: the strip's
      colour order isn't GRB (tell Claude). One row wrong or dark: that row's data or power.
- [ ] **All white:** every LED dim white. A row that fades or turns yellow towards one end has a bad
      power tap.
- [ ] **Words, then corner dots:** each word lights alone, then D1 to D4 one at a time.

## 1. Perfboard basics (no LEDs needed)

- [ ] Flash over USB, open the monitor. Expect `wordclock 0.1.0, boot 1, reset: power on` and a line
      `setup WiFi "Wordclock", password xxxxxxxxxx`. **Write the password on the label.** It must be the
      same after a restart.
- [ ] With a new DS3231: `time not valid` every 10 s. (Set the time in section 2.) Without a valid time
      the clock keeps the setup WiFi on for 20 minutes, then listens for DCF77 for 10 (WiFi off), and so on.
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

## 4. Updates and rollback (needs the home WiFi from section 3)

Releases are public on GitHub. Before the first one, give `gh` permission to push the build workflow
(once): `gh auth refresh -h github.com -s workflow`.

- [ ] With no release published yet, "Check now" on the page says `check failed (HTTP 404)` and nothing
      installs.
- [ ] Set `WORDCLOCK_VERSION` in `firmware/wordclock/src/app/version_info.h` to `0.1.1`, commit, and run
      `fw.py release` (GitHub builds and publishes it; use `fw.py release --local` if the GitHub build
      fails). The clock, still on 0.1.0, installs it on "Check now", restarts, shows v0.1.1, and the log
      says `new firmware 0.1.1 on trial`, then after 10 minutes `marked valid`.
- [ ] Set the version to `0.1.2`, build `fw.py compile --crash-test`, and upload `out/fw/firmware.bin`
      with the page's "Upload firmware file". It restarts, crashes after 30 s, and comes back on **0.1.1**
      by itself; the log says `rolled back from upload`. Set the version back and rebuild normally.
- [ ] Start an upload and pull the USB-C power halfway: the clock boots the old version.
- [ ] Publish one more version (0.1.3), press "Check now" and pull the USB-C power **during the
      download** (within the first ~20 s). The old version boots; the next "Check now" installs 0.1.3
      normally (an interrupted download is never held against a version).
- [ ] Note: restarting the clock (button or power) during the 10-minute trial counts as a failed trial:
      the clock returns to the old version and won't install that version again. Publish a newer
      version to try again.

## 5. LED glitch test (LEDs wired, 1 hour)

- [ ] Build `fw.py compile --soak` (add `--dev-cap` if the PC's USB powers the clock) and flash it. The
      clock fades through every word, one after the other, at 30 %.
- [ ] Keep a phone on the setup WiFi reloading the page every few seconds, for an hour. **Any flicker,
      wrong colour or stray lit LED = fail.**
- [ ] On fail: tell Claude. `firmware/wordclock/src/hw/leds.cpp` is the only file that knows the LED
      library; it switches to FastLED 3.10.3 and you repeat this test.
- [ ] Flash the normal build afterwards.

## 6. The display

- [ ] The time reads right and the words fade over about a second when the minute changes.
- [ ] Cover the sensor hole: the clock dims smoothly over ~15 s; uncover: it comes back up.
- [ ] Unplug the BH1750: the brightness settles in the middle between darkest and brightest.
- [ ] Drag "Darkest" or "Brightest" on the page: the clock shows that brightness while you drag, then
      returns to auto-dim after 10 s.
- [ ] With no valid time (new DS3231 without a battery, or after its battery was out): only the four
      corner dots glow, dimly.
- [ ] Hold the button 10 s: the corner dots blink when it's time to release.

## 7. Test mode and calibration

- [ ] "Words one by one" lights every word for 2 s, then the greeting; nothing glows in the hidden
      letters or the fillers next to a lit word.
- [ ] **Current test** (power from the USB-C supply, *not* a `--dev-cap` build): put a USB power meter or
      a multimeter in the 5 V line and press "Current test". The first 10 LEDs go full red, green, blue,
      then dark, 10 s each, repeating. Note the four readings in mA: R, G, B, D (dark).
      Put them into `firmware/wordclock/src/core/tuning.h`:
      `POWER = {(R-D)/10, (G-D)/10, (B-D)/10, D}`.
- [ ] **Darkest default:** in a dark room, drag "Darkest" down until the words are only just easy to read
      from sofa distance. Put that number into `darkestPct` in `firmware/wordclock/src/core/settings.h`.
- [ ] **Colours:** with "Warmth" at warmer and cooler, judge the white; adjust `WARMEST` / `COOLEST` in
      `tuning.h` if needed. Press "Greeting" and judge the rose; adjust `ROSE`.
- [ ] Rebuild, run the PC tests (`.venv/Scripts/python -m pytest -q`), flash, commit.

## 8. Birthday

- [ ] Set the birthday to today's date and Save: the greeting glows rose beside the time. Clear the day
      and month (empty) and Save: it goes dark.
- [ ] Midnight: set the birthday to tomorrow, then set the clock to 23:59:30 German time today, e.g. with
      Python: `python -c "import datetime as d;print(int(d.datetime(2026,12,20,22,59,30,tzinfo=d.timezone.utc).timestamp()*1000))"`
      (22:59:30 UTC = 23:59:30 CET; adjust the date) and
      `curl -d "utc_ms=<number>" http://<clock-ip>/api/time`. At midnight the greeting appears. Set the
      real time again with "Set time from this phone" afterwards.
- [ ] At the handover, enter her real birthday on the page.

## 9. DCF77 without a radio signal (in the US)

- [ ] Unplug the T wire of the DCF77 receiver at J4. Put a jumper wire from IO4 to IO3.
- [ ] Build `fw.py compile --dcf-inject`, flash it, open the monitor. The log says
      `DCF77 INJECTION BUILD` and `DCF77: listening, WiFi off`. Within about 3 minutes it says
      `time set by dcf77` and the clock jumps 3 h 20 min ahead.
- [ ] Set `INJECT_ACTIVE_HIGH` in `firmware/wordclock/src/app/app.cpp` to `false`, rebuild, flash: same
      result (the decoder detects the inverted signal by itself).
- [ ] Flash the normal build, remove the jumper, reconnect J4, and set the real time from your phone.
- [ ] **WiFi off and on again** (normal build, home WiFi joined): on the page press "Listen for DCF77
      now". The setup WiFi disappears; after 10 minutes (no signal in the US) the log says
      `DCF77: stopped listening, WiFi on`. Check that the setup WiFi, the home WiFi, the page and
      `wordclock.local` all come back. This is what happens after every DCF77 window in Germany.

## 10. In Germany

- [ ] Join her WiFi on the page; enter her birthday; check `http://wordclock.local` (or the IP).
- [ ] "Listen for DCF77 now": within 10 minutes the log should say `time set by dcf77`. If it never
      does, the clock still keeps time from the internet and the DS3231.
- [ ] Stick the label with the setup WiFi password on the back cover.
