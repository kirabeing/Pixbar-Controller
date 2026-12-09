# Pixbar Controller (Ulanzi TC002)

A free, simple alternative to the Ulanzi Studio app for the **Ulanzi TC002 Pixbar** pixel clock (52x16) running **AWTRIX NG**. Open it in your browser and change what the clock displays over your Wi-Fi: send text and notifications, switch apps, draw pixel art, adjust brightness, set the time zone and more. It's a single small Python server with nothing to install. A focus timer is included as an extra.

> **Why it exists:** the stock Ulanzi Studio app is limited and hard to use, and the popular AWTRIX 3 flasher is for the older TC001, not the TC002. This gives TC002 owners a simple way to control the clock.
>
> **Unofficial.** Not affiliated with or endorsed by Ulanzi or the AWTRIX project. Use at your own risk.

## 1. Get the right firmware on the clock (one time)

The TC002 is not an ESP32 like the TC001, so the AWTRIX 3 web flasher does not work on it.
It needs **AWTRIX NG**:

1. Download the TC002 USB installer: https://blueforcer.github.io/awtrix-ng/tc002/getting-started/tc002/
2. Plug the clock in with a USB-C **data** cable and switch it on.
3. Enter your 2.4 GHz Wi-Fi name and password, press **Install AWTRIX NG**, and do not unplug it until it finishes.
4. The clock shows its IP address when done (press "+" to reach the status app if it shows the time). You can also look for `awtrixng-xxxxxx` in your router's device list.
   If it can't join your Wi-Fi it opens a hotspot `awtrixng-xxxxxx`; connect to it and open http://192.168.4.1.

## 2. Run the controller

Easiest: double-click `start.bat` (Windows) or `start.command` (Mac). Always use http://localhost:8765, never open index.html directly.

Needs Python 3.8+ (nothing to install).

    python3 server.py

Open http://localhost:8765, type the clock's IP, press **Connect**.
On Windows use `py server.py`. Add `--bind 0.0.0.0` to open it from your phone (http://<computer-ip>:8765).

## Try it without a clock

    python3 mock_clock.py     # fake clock on 127.0.0.1:8099
    python3 server.py         # then connect to 127.0.0.1:8099

## Notes
- Focus timer: Space/Enter starts or pauses, so a Bluetooth button that sends a keypress works while the tab is focused. Keep the tab open while it runs.
- If something is rejected, the **Advanced** tab sends any request by hand and the log shows the clock's error.
- Based on the AWTRIX NG TC002 HTTP API: https://blueforcer.github.io/awtrix-ng/tc002/reference/http/

## Standalone lava timer (runs on the clock)
Timer tab → **Install on clock**, then **Show on clock**. Knob press / middle button = start or pause, knob turn = minutes, long press = reset. If installing says scripting is off, turn on `scriptingEnabled` in the clock's System settings.

### Mini version
Timer tab → **Install mini** / **Show mini**: small lava lamp on the left, timer on the right. The wax starts cold and warms (turns orange, floats up, moves faster) as the session runs. Same controls. The full-screen version (`lava_timer.ax`) is unchanged and can be installed alongside it.

### Want a more realistic lamp?
The AWTRIX hub has a community "LavaLamp" script by toinux with merging blobs. Download it there and install it with the Scripts tab. It isn't bundled here because it has its own author and license.

## Install any script
Scripts tab → choose a downloaded `.ax` file (or paste it), check the name, **Install on clock**, then **Show on clock**.

## Time & rotation tab
Set the time zone (the clock takes its time from the internet; the default zone is Germany, which is why the time can look wrong), how long each screen is shown, the transition style/length, auto-rotate on/off, and the clock face/12-24h/date format.

## Notes
- The clock's address and username are saved in your browser; the password is not.
- Only install scripts you trust: they run on your clock.
- `--bind 0.0.0.0` exposes the controller to your whole network.

## License
CC0 1.0 Universal (public domain), see [LICENSE](LICENSE).
