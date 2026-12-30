#!/usr/bin/env python3
"""Pre-upload QC check for a finished video (local, no network).

Uses ffprobe/ffmpeg if available to check duration, resolution, codecs,
integrated loudness (LUFS), true peak, and long near-silent gaps — the
faults that make an upload play quiet, clip after YouTube re-encodes, or
feel dead between lines. YouTube normalises loudness to about -14 LUFS,
so much quieter than that plays quieter than other videos, and peaks
above -1 dB can distort after re-encoding.

Exit code is 1 when a hard fault is found (no audio/video stream, or a
true peak over 0 dB), 0 otherwise. Warnings never fail the check.
"""
import argparse, json, re, shutil, subprocess, sys

TARGET_LUFS = -14.0
PEAK_LIMIT_DB = -1.0
QUIET_LUFS = -17.0
LOUD_LUFS = -12.0


def _run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True)


def probe(path):
    """Return duration/resolution/codecs from ffprobe."""
    out = _run(["ffprobe", "-v", "quiet", "-print_format", "json",
                "-show_format", "-show_streams", path])
    if out.returncode != 0:
        raise ValueError(f"ffprobe could not read {path}")
    data = json.loads(out.stdout)
    video = next((s for s in data.get("streams", [])
                  if s.get("codec_type") == "video"), None)
    audio = next((s for s in data.get("streams", [])
                  if s.get("codec_type") == "audio"), None)
    fmt = data.get("format", {})
    return {
        "duration_seconds": float(fmt.get("duration", 0) or 0),
        "size_bytes": int(fmt.get("size", 0) or 0),
        "width": video.get("width") if video else None,
        "height": video.get("height") if video else None,
        "video_codec": video.get("codec_name") if video else None,
        "audio_codec": audio.get("codec_name") if audio else None,
    }


def parse_loudnorm(stderr):
    """Extract (integrated LUFS, true peak dB) from loudnorm JSON output."""
    blocks = re.findall(r"\{[^{}]*\"input_i\"[^{}]*\}", stderr, re.S)
    if not blocks:
        return None, None
    stats = json.loads(blocks[-1])
    try:
        return float(stats["input_i"]), float(stats["input_tp"])
    except (KeyError, ValueError):
        return None, None


def loudness(path):
    out = _run(["ffmpeg", "-i", path, "-vn",
                "-af", "loudnorm=print_format=json", "-f", "null", "-"])
    return parse_loudnorm(out.stderr)


def parse_silences(stderr, min_seconds=2.0):
    """Return [(start, end)] near-silent gaps of at least min_seconds."""
    starts = [float(x) for x in re.findall(r"silence_start:\s*([\d.]+)", stderr)]
    ends = [float(x) for x in re.findall(r"silence_end:\s*([\d.]+)", stderr)]
    gaps = []
    for start, end in zip(starts, ends):
        if end - start >= min_seconds:
            gaps.append((round(start, 1), round(end, 1)))
    return gaps


def silences(path, min_seconds=2.0, threshold_db=-45):
    out = _run(["ffmpeg", "-i", path, "-vn",
                "-af", f"silencedetect=noise={threshold_db}dB:d={min_seconds}",
                "-f", "null", "-"])
    return parse_silences(out.stderr, min_seconds)


def evaluate(stats):
    """Return (failures, warnings) for a stats dict from check()."""
    failures, warnings = [], []
    if not stats.get("video_codec"):
        failures.append("no video stream")
    if not stats.get("audio_codec"):
        failures.append("no audio stream")
    width, height = stats.get("width"), stats.get("height")
    if width and height:
        if width < 1280:
            warnings.append(f"resolution {width}x{height} is below 720p")
        if abs(width / height - 16 / 9) > 0.02:
            warnings.append(f"aspect ratio {width}x{height} is not 16:9")
    peak = stats.get("true_peak_db")
    if peak is not None and peak > 0:
        failures.append(
            f"true peak {peak:+.1f} dB is over full scale — "
            "it will clip, especially after YouTube re-encodes")
    elif peak is not None and peak > PEAK_LIMIT_DB:
        warnings.append(
            f"true peak {peak:+.1f} dB is above the {PEAK_LIMIT_DB:.0f} dB "
            "safety line — small clipping risk after YouTube re-encodes")
    lufs = stats.get("loudness_lufs")
    if lufs is not None:
        if lufs < QUIET_LUFS:
            warnings.append(
                f"loudness {lufs:.1f} LUFS is quiet — YouTube normalises "
                f"to about {TARGET_LUFS:.0f} LUFS, so this will play "
                "quieter than other videos")
        elif lufs > LOUD_LUFS:
            warnings.append(
                f"loudness {lufs:.1f} LUFS is loud — YouTube will turn "
                f"it down toward {TARGET_LUFS:.0f} LUFS")
    gaps = stats.get("silent_gaps") or []
    if gaps:
        longest = max(end - start for start, end in gaps)
        warnings.append(
            f"{len(gaps)} near-silent gap(s) of 2s or more "
            f"(longest {longest:.1f}s) — check for dead air between lines")
    return failures, warnings


def check(path):
    stats = probe(path)
    if stats["audio_codec"]:
        stats["loudness_lufs"], stats["true_peak_db"] = loudness(path)
        stats["silent_gaps"] = silences(path)
    else:
        stats["loudness_lufs"] = stats["true_peak_db"] = None
        stats["silent_gaps"] = []
    failures, warnings = evaluate(stats)
    stats["failures"], stats["warnings"] = failures, warnings
    stats["result"] = "fail" if failures else ("warn" if warnings else "pass")
    return stats


def report(path, stats):
    lines = [f"{path}: {stats['result'].upper()}"]
    lines.append(
        f"  {stats['duration_seconds']:.1f}s  "
        f"{stats['width']}x{stats['height']}  "
        f"video={stats['video_codec']} audio={stats['audio_codec']}  "
        f"{stats['size_bytes'] / 1e6:.1f} MB")
    if stats.get("loudness_lufs") is not None:
        lines.append(
            f"  loudness {stats['loudness_lufs']:.1f} LUFS  "
            f"true peak {stats['true_peak_db']:+.1f} dB")
    for failure in stats["failures"]:
        lines.append(f"  FAIL: {failure}")
    for warning in stats["warnings"]:
        lines.append(f"  warn: {warning}")
    return "\n".join(lines)


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("videos", nargs="+", help="finished video file(s) to check")
    p.add_argument("--json", action="store_true", help="print JSON instead")
    a = p.parse_args(argv)
    for tool in ("ffprobe", "ffmpeg"):
        if not shutil.which(tool):
            print(f"error: {tool} not found — install ffmpeg to run QC",
                  file=sys.stderr)
            return 2
    results, failed = {}, False
    for path in a.videos:
        try:
            stats = check(path)
        except (ValueError, OSError) as exc:
            print(f"{path}: FAIL\n  FAIL: {exc}")
            failed = True
            continue
        results[path] = stats
        failed = failed or stats["result"] == "fail"
        if not a.json:
            print(report(path, stats))
    if a.json:
        print(json.dumps(results, indent=2))
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
