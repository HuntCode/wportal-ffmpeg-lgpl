#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Binary compliance & dependency audit for pure-LGPLv2.1 no-openh264 FFmpeg builds.
"""

import argparse
import re
import subprocess
import sys
from pathlib import Path

FORBIDDEN_MARKERS = (
    b"--enable-gpl",
    b"--enable-nonfree",
    b"--enable-version3",
    b"nonfree and unredistributable",
    b"--enable-libx264",
    b"--enable-libx265",
    b"--enable-libfdk-aac",
    b"--enable-libopenh264",
    b"libopenh264",
    b"openh264",
    b"CWelsDecoder",
    b"H264SVCEncoder",
)


def audit_dir(target: str, lib_dir: Path) -> None:
    if target.startswith("windows-"):
        bins = sorted(p for p in lib_dir.glob("*.dll") if p.is_file())
        expected_prefixes = ("avcodec-62.dll", "avutil-60.dll", "swresample-6.dll", "swscale-9.dll")
    elif target.startswith("macos-"):
        bins = sorted(p for p in lib_dir.glob("lib*.dylib") if p.is_file() and not p.is_symlink())
        expected_prefixes = ("libavcodec.62.dylib", "libavutil.60.dylib", "libswresample.6.dylib", "libswscale.9.dylib")
    else:
        bins = sorted(p for p in lib_dir.glob("lib*.so.*.*.*") if p.is_file() and not p.is_symlink())
        expected_prefixes = ("libavcodec.so.62.", "libavutil.so.60.", "libswresample.so.6.", "libswscale.so.9.")

    assert len(bins) == 4, f"Expected 4 core FFmpeg binaries in {lib_dir}, found {[p.name for p in bins]}"
    for pref in expected_prefixes:
        assert any(p.name.startswith(pref) for p in bins), f"Missing {pref}* in {[p.name for p in bins]}"

    for b in bins:
        raw = b.read_bytes()
        raw_lower = raw.lower()
        for marker in FORBIDDEN_MARKERS:
            assert marker.lower() not in raw_lower, f"Forbidden marker {marker!r} found in {b.name}"

    avutil = next(p for p in bins if "avutil" in p.name)
    avcodec = next(p for p in bins if "avcodec" in p.name)
    assert b"LGPL version 2.1" in avutil.read_bytes(), f"Missing 'LGPL version 2.1' marker in {avutil.name}"

    avcodec_raw = avcodec.read_bytes()
    if target.startswith("windows-"):
        for req in (b"h264_mf", b"h264_nvenc", b"h264_amf", b"h264_qsv", b"d3d11va"):
            assert req in avcodec_raw, f"Missing expected Windows HW codec {req!r} in {avcodec.name}"
        # Verify zero non-system MinGW/MSYS2 DLL dependencies across all 4 DLLs
        for b in bins:
            out = subprocess.check_output(["objdump", "-p", str(b)], text=True, errors="replace")
            dlls = [m.group(1) for m in re.finditer(r"DLL Name:\s*(\S+)", out)]
            print(f"[AUDIT] {b.name} DLL imports: {dlls}")
            for d in dlls:
                dl = d.lower()
                assert not dl.startswith(("libgcc", "libstdc++", "libwinpthread", "zlib", "libbz2", "liblzma", "libiconv", "libopenh264")), (
                    f"Forbidden non-system runtime DLL dependency {d!r} in {b.name}"
                )
    elif target.startswith("macos-"):
        expected_arch = "arm64" if target.endswith("arm64") else "x86_64"
        for req in (b"h264_videotoolbox", b"hevc_videotoolbox"):
            assert req in avcodec_raw, f"Missing expected macOS HW codec {req!r} in {avcodec.name}"
        for b in bins:
            archs = subprocess.check_output(["lipo", "-archs", str(b)], text=True).strip()
            assert archs == expected_arch, f"Expected arch {expected_arch} for {b.name}, got {archs!r}"
            out = subprocess.check_output(["otool", "-L", str(b)], text=True)
            for line in out.splitlines()[1:]:
                dep = line.strip().split()[0]
                assert not dep.startswith(("/opt/homebrew/", "/usr/local/")), (
                    f"Homebrew/local dylib leaked into {b.name}: {dep}"
                )
    else:
        for req in (b"h264_vaapi", b"h264_v4l2m2m", b"h264_nvenc"):
            assert req in avcodec_raw, f"Missing expected Linux HW codec {req!r} in {avcodec.name}"
        out = subprocess.check_output(["readelf", "-d", str(avcodec)], text=True, errors="replace")
        needed = re.findall(r"Shared library:\s*\[([^\]]+)\]", out)
        print(f"[AUDIT] {avcodec.name} NEEDED: {needed}")
        for dep in needed:
            assert "openh264" not in dep.lower() and "x264" not in dep.lower() and "x265" not in dep.lower(), (
                f"Forbidden shared lib dependency {dep!r} in {avcodec.name}"
            )

    sizes = ", ".join(f"{p.name}={p.stat().st_size / 1048576:.1f}MB" for p in bins)
    print(f"[PASS] Pure-LGPLv2.1 no-openh264 audit passed for {target}: {sizes}")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--target", required=True)
    parser.add_argument("--lib-dir", required=True, type=Path)
    args = parser.parse_args()
    audit_dir(args.target, args.lib_dir)
    return 0


if __name__ == "__main__":
    sys.exit(main())
