#!/usr/bin/env python3
"""Check a WAV file's level before upload (stdlib only, no network).

Reports peak and RMS level in dBFS and the gain needed to reach a target
RMS level. This is a practical pre-upload check, not a broadcast LUFS
meter: YouTube normalizes to about -14 LUFS, so aim near that and keep
peaks below -1 dBFS to avoid clipping after encoding.
"""
import argparse, math, struct, sys, wave

def analyze(path):
    with wave.open(path, "rb") as w:
        channels, width, rate, frames = w.getnchannels(), w.getsampwidth(), w.getframerate(), w.getnframes()
        raw = w.readframes(frames)
    if width == 2:
        samples = struct.unpack(f"<{len(raw)//2}h", raw); full = 32768.0
    elif width == 4:
        samples = struct.unpack(f"<{len(raw)//4}i", raw); full = 2147483648.0
    elif width == 1:
        samples = [b - 128 for b in raw]; full = 128.0
    else:
        raise ValueError(f"unsupported sample width: {width} bytes")
    if not samples:
        raise ValueError("empty audio file")
    peak = max(abs(s) for s in samples) / full
    rms = math.sqrt(sum((s / full) ** 2 for s in samples) / len(samples))
    def db(x):
        return 20 * math.log10(x) if x > 0 else float("-inf")
    return {"channels": channels, "sample_rate": rate,
            "duration_seconds": frames / rate,
            "peak_dbfs": db(peak), "rms_dbfs": db(rms)}

def report(stats, target_rms=-16.0):
    gain = target_rms - stats["rms_dbfs"]
    lines = [
        f"Duration: {stats['duration_seconds']:.1f}s  "
        f"{stats['channels']} channel(s)  {stats['sample_rate']} Hz",
        f"Peak: {stats['peak_dbfs']:.1f} dBFS",
        f"RMS:  {stats['rms_dbfs']:.1f} dBFS",
        f"Gain to reach {target_rms:.0f} dBFS RMS: {gain:+.1f} dB",
    ]
    if stats["peak_dbfs"] > -1.0:
        lines.append("Warning: peak above -1 dBFS may clip after encoding.")
    if abs(gain) <= 1.0:
        lines.append("Level looks ready for upload.")
    return "\n".join(lines)

def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("wav")
    p.add_argument("--target-rms", type=float, default=-16.0)
    a = p.parse_args(argv)
    print(report(analyze(a.wav), a.target_rms))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
