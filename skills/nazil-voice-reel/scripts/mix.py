"""Mix voice + music + effects + ambience into the reel soundtrack.

  python mix.py mix.json

mix.json:
{
  "film": 57.6,
  "vo": "assets/audio/vo_fit.wav",          # already placed on the film timeline (fit_vo.py), or
  "vo_offset": 0,                           # seconds to delay a raw take
  "music": {"file": "assets/music/bed_calm.mp3", "under_db": 18,
            "env": [[0, 0], [33.0, 0], [33.6, 8], [41.0, 3]]},   # [time, dB above the base]
  "cues": [{"file": "assets/sfx/tick.wav", "t": 4.4, "peak": -22},
           {"file": "assets/sfx/riser_impact.mp3", "t": 16.5, "peak": -13},
           {"file": "assets/sfx/glass.mp3", "t": 20.9, "peak": -24, "trim": [0, 1.6], "fade_out": 0.6}],
  "ambience": [{"file": "night.mp3", "t": 43.0, "dur": 14.6, "under_db": 26, "fade_in": 1.5, "fade_out": 1.8}],
  "out": "assets/audio/soundtrack.wav", "lufs": -14, "tp": -1.0
}
Music shorter than the film is looped; the master is two-pass loudness-normalised.
"""
import json, os, re, subprocess, sys

SR = 48000


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode:
        sys.exit(r.stderr[-2500:])
    return r


def lufs(p, af=None):
    chain = (af + "," if af else "") + "ebur128"
    return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", run(["ffmpeg", "-hide_banner", "-nostats", "-i", p, "-af", chain, "-f", "null", "-"]).stderr)[-1])


def peak(p, trim=None):
    af = (f"atrim={trim[0]}:{trim[1]}," if trim else "") + "astats=measure_overall=Peak_level:measure_perchannel=0"
    m = re.findall(r"Peak level dB:\s+(-?[\d.]+)", run(["ffmpeg", "-hide_banner", "-nostats", "-i", p, "-af", af, "-f", "null", "-"]).stderr)
    return float(m[-1]) if m else -20.0


def env_expr(points, base):
    pts = [(t, 10 ** ((base + o) / 20)) for t, o in points]
    e = f"{pts[-1][1]:.5f}"
    for (t0, g0), (t1, g1) in reversed(list(zip(pts[:-1], pts[1:]))):
        e = f"if(lt(t,{t1:.3f}),{g0:.5f}+({g1:.5f}-{g0:.5f})*(t-{t0:.3f})/{max(t1-t0,0.001):.3f},{e})"
    return f"if(lt(t,{pts[0][0]:.3f}),{pts[0][1]:.5f},{e})"


def main():
    try:
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    except Exception:
        pass
    cfg = json.load(open(sys.argv[1], encoding="utf-8"))
    os.chdir(os.path.dirname(os.path.abspath(sys.argv[1])) or ".")
    film, vo, off = cfg["film"], cfg["vo"], cfg.get("vo_offset", 0)
    tmp_bed, tmp_pre = "_bed.wav", "_pre.wav"
    vo_i = lufs(vo)
    inputs = ["-i", vo]
    fc = [f"[0:a]aresample={SR},aformat=channel_layouts=stereo,adelay={int(off*1000)}|{int(off*1000)},apad=whole_dur={film}[vo]"]
    mix = ["[vo]"]
    m = cfg.get("music")
    if m:
        run(["ffmpeg", "-v", "error", "-y", "-stream_loop", "-1", "-i", m["file"], "-t", str(film), "-ar", str(SR), "-ac", "2", tmp_bed])
        base = (vo_i - m.get("under_db", 18)) - lufs(tmp_bed)
        inputs += ["-i", tmp_bed]
        fc.append(f"[1:a]afade=t=in:d=1.0,afade=t=out:st={film-2.2}:d=2.2,volume='{env_expr(m.get('env', [[0, 0]]), base)}':eval=frame[mus]")
        mix.append("[mus]")
    items = [(c, "cue") for c in cfg.get("cues", [])] + [(c, "amb") for c in cfg.get("ambience", [])]
    for c, kind in items:
        idx = len(inputs) // 2
        inputs += ["-i", c["file"]]
        ch = f"[{idx}:a]aresample={SR},aformat=channel_layouts=stereo"
        if c.get("trim"):
            ch += f",atrim={c['trim'][0]}:{c['trim'][1]},asetpts=PTS-STARTPTS"
        if c.get("dur"):
            ch += f",apad,atrim=0:{c['dur']}"
        if kind == "amb":
            g = (vo_i - c.get("under_db", 26)) - lufs(c["file"], f"atrim={c['trim'][0]}:{c['trim'][1]}" if c.get("trim") else None)
        else:
            g = c.get("peak", -22) - peak(c["file"], c.get("trim"))
        if c.get("fade_in"):
            ch += f",afade=t=in:d={c['fade_in']}"
        if c.get("fade_out"):
            d = c.get("dur") or ((c["trim"][1] - c["trim"][0]) if c.get("trim") else None)
            if d:
                ch += f",afade=t=out:st={max(0, d - c['fade_out'])}:d={c['fade_out']}"
        t = max(0, c["t"])
        ch += f",volume={g:.2f}dB,adelay={int(t*1000)}|{int(t*1000)}[x{idx}]"
        fc.append(ch); mix.append(f"[x{idx}]")
    fc.append("".join(mix) + f"amix=inputs={len(mix)}:normalize=0:duration=first,atrim=0:{film}[pre]")
    run(["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", ";".join(fc), "-map", "[pre]", "-ac", "2", "-ar", str(SR), tmp_pre])
    L, TP = cfg.get("lufs", -14), cfg.get("tp", -1.0)
    r = run(["ffmpeg", "-hide_banner", "-nostats", "-i", tmp_pre, "-af", f"loudnorm=I={L}:TP={TP}:LRA=11:print_format=json", "-f", "null", "-"]).stderr
    j = json.loads(r[r.rindex("{"):r.rindex("}") + 1])
    ln = (f"loudnorm=I={L}:TP={TP}:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}"
          f":measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true")
    out = cfg.get("out", "soundtrack.wav")
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    run(["ffmpeg", "-v", "error", "-y", "-i", tmp_pre, "-af", ln + f",aresample={SR}", "-ac", "2", "-t", str(film), out])
    for f in (tmp_bed, tmp_pre):
        if os.path.exists(f):
            os.remove(f)
    print(f"VO {vo_i:.1f} LUFS; {len(items)} cues; master {lufs(out):.1f} LUFS -> {out}")


if __name__ == "__main__":
    main()
