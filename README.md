# WPortal FFmpeg Pure-LGPL Builds (`--disable-libopenh264`)

Reproducible, pure **LGPL-2.1-or-later** shared FFmpeg (`8.1.4`) builds for WPortal desktop targets (`windows-x64`, `linux-x64`, `linux-arm64`, `macos-arm64`, `macos-x64`), strictly compiled with:

- `--disable-gpl`
- `--disable-nonfree`
- `--disable-version3`
- `--disable-libopenh264` (zero source-compiled/non-Cisco OpenH264)
- Only the 4 core shared libraries required by WPortal: `avcodec` (62), `avutil` (60), `swresample` (6), `swscale` (9)

## Hardware Acceleration Included

| Platform | Hardware Decode / Encode |
| :--- | :--- |
| **Windows x64** | D3D11VA, DXVA2, Media Foundation (`h264_mf`), NVENC (`h264_nvenc`, MIT `nv-codec-headers`), AMF (`h264_amf`, MIT headers), QSV (`h264_qsv`, MIT `libvpl`) |
| **Linux x64 / arm64** | VA-API (`h264_vaapi`), V4L2 M2M (`h264_v4l2m2m`), NVENC/NVDEC (`h264_nvenc`, MIT `nv-codec-headers`) |
| **macOS arm64 / x64** | VideoToolbox (`h264_videotoolbox`), AudioToolbox (deployment target macOS 13.0+, zero Homebrew runtime deps) |

## License & Corresponding Source

- FFmpeg source: https://ffmpeg.org/releases/ffmpeg-8.1.4.tar.xz (Copyright (C) 2000-2026 the FFmpeg developers, **LGPL-2.1-or-later**).
- Build scripts, patches (none), and CI workflows in this repository are published publicly so any user may inspect, reproduce, modify, and relink WPortal's dynamically linked FFmpeg libraries in accordance with LGPL-2.1.
