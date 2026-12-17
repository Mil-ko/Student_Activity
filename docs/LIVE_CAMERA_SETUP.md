# Live Camera Setup Guide (Linux & Android Phone)

This guide covers connecting an Android phone (via USB or Wi-Fi) or a standard Linux USB webcam to the [app/server.py](../app/server.py) live monitoring dashboard without modifying any dataset files.

---

## Quick Launch

```bash
/home/miko/Work/Student_Activity/.venv/bin/python /home/miko/Work/Student_Activity/app/server.py
```

Open `http://127.0.0.1:8000` in your browser. The **Live Android / USB Camera Activity Monitoring** panel sits at the top of the dashboard.

---

## Connection Method A: Android over USB via `adb forward` (Recommended)

Running HTTP MJPEG over a USB ADB tunnel avoids Wi-Fi drops, keeps latency consistent (`~4–12 ms` acquisition overhead on steady streams), and requires no kernel module.

1. On your Android phone, enable **Developer Options -> USB Debugging**, then connect the phone to the laptop via USB.
2. Verify ADB sees the phone:
   ```bash
   adb devices
   ```
   Confirm your serial number shows `device` (not `unauthorized`; accept the RSA prompt on the phone screen if prompted).
3. Start an Android camera server app such as:
   - **IP Webcam** (Android): Tap **Start server** (default HTTP MJPEG path `/video` on port `8080`).
   - **DroidCam** (Android): Note the port shown (default `4747`, MJPEG path `/video`).
4. Forward the phone port to `127.0.0.1` over USB:
   ```bash
   # For IP Webcam (port 8080):
   adb forward tcp:8080 tcp:8080

   # Or for DroidCam (port 4747):
   adb forward tcp:4747 tcp:4747
   ```
5. In the dashboard **Camera Source** field, enter `http://127.0.0.1:8080/video` (or `http://127.0.0.1:4747/video`), pick a **Processing Cap** (recommended: `10 FPS`), and click **Start Camera**.

---

## Connection Method B: Android USB Virtual Webcam via `scrcpy` + `v4l2loopback` (Android 12+)

If you prefer exposing the Android camera as a standard `/dev/videoN` V4L2 device:

1. Create a virtual loopback node (example `/dev/video2`):
   ```bash
   sudo modprobe v4l2loopback exclusive_caps=1 video_nr=2 card_label="AndroidCam"
   ```
2. Stream the Android rear camera directly to `/dev/video2` (`scrcpy >= 2.2` on Android 12+):
   ```bash
   scrcpy --video-source=camera --camera-facing=back --camera-size=1280x720 --v4l2-sink=/dev/video2 --no-playback
   ```
3. In the dashboard, click **Refresh** next to **Detected Linux V4L2 Devices**, select `AndroidCam (/dev/video2)`, and click **Start Camera**.

---

## Connection Method C: Android Wireless Stream (Wi-Fi / Hotspot)

1. Connect both laptop and phone to the same Wi-Fi LAN or mobile hotspot.
2. Start your Android streaming app (e.g., IP Webcam, DroidCam, or an RTSP camera app) and note the phone's IPv4 address.
3. Enter the exact stream URL into **Camera Source**:
   - IP Webcam MJPEG: `http://<PHONE_IP>:8080/video`
   - DroidCam MJPEG: `http://<PHONE_IP>:4747/video`
   - RTSP stream: `rtsp://<PHONE_IP>:8554/h264_ulaw.sdp`

---

## Connection Method D: Linux Built-In or USB Webcam (`/dev/video*`)

1. Inspect connected capture nodes on Linux:
   ```bash
   v4l2-ctl --list-devices
   ```
   *(Note: UVC webcams often create two nodes such as `/dev/video0` and `/dev/video1`; the `index=0` node is the video capture stream, while `index=1` is V4L2 metadata. The dashboard filters out metadata-only nodes automatically.)*
2. If opening `/dev/videoN` fails with permission errors outside a root session, add your Linux user to the `video` group and re-login:
   ```bash
   sudo usermod -aG video "$USER"
   ```
3. Select the detected device in the dropdown (or enter `0`, `/dev/video0`, `/dev/video2`, etc.) and click **Start Camera**.

---

## Operational Notes & Scope

- **Configurable Source:** Never hardcodes a camera index or URL; switch sources anytime via **Stop Camera** -> new source -> **Start Camera**.
- **Auto-Reconnect:** If the USB cable or phone Wi-Fi briefly drops, status transitions cleanly to `DISCONNECTED` / `RECONNECTING` and automatically resumes when the stream returns.
- **CPU / FPS Pacing:** Use the **10 FPS** cap on laptops or Raspberry Pi edge nodes to preserve CPU headroom (`Max Speed` benchmarks peak throughput).
- **Whole-Frame Model Scope:** The active model ([student_activity_mobilenetv3.onnx](../model/student_activity_mobilenetv3.onnx)) performs **whole-image 5-class activity classification and scene-level count estimation**, not individual per-student bounding-box detection.
