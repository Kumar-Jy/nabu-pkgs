# camera-bridge

Exposes the Xiaomi Pad 5 front and back cameras as standard single-plane V4L2
devices named `Nabu Front Camera` (`/dev/video42`) and `Nabu Back Camera`
(`/dev/video43`) through `v4l2loopback`.

Apps with WebRTC or legacy V4L2 backends (such as Telegram, browsers, Discord,
and OBS) can select either device directly:

```text
libcamera front/back -> GStreamer -> /dev/video42 and /dev/video43 -> V4L2 apps
```

The hardware camera ISP can only run one sensor at a time, so
`nabu-camera-manager` keeps a lightweight placeholder stream on the inactive
device and hands over the real camera pipeline to whichever device an app opens.

## Usage

```bash
camera-bridge enable   # start now and at login (enabled automatically on install)
camera-bridge disable  # stop and disable at login
camera-bridge start
camera-bridge status
camera-bridge stop
```

## Notes

- `camera-bridge` requires the `v4l2loopback` RPM, which provides the kernel
  module built for the exact installed nabu Fedora kernel release.
- Both cameras are exposed at `1280x960` (`YUYV`, `30fps`) and follow the tablet
  orientation automatically via `iio-sensor-proxy`.
- Portrait frames use side borders; landscape frames use the full 4:3 frame.
- Nabu's camera ISP runs in software, so the active camera uses noticeable CPU.
- To force a fixed rotation, set `NABU_CAMERA_ROTATION` to `90r`, `90l`, `180`,
  or `identity` in the service environment.
