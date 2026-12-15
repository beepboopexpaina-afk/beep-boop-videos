#!/usr/bin/env python3
"""usage: run.py video.py stills t1,t2,..   |   run.py video.py chunk out.mp4 f0 f1   |   run.py video.py make out.mp4
video.py must define CONFIG (see engine.configure) after `import engine as E`."""
import sys, importlib.util, subprocess, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import engine as E
spec = importlib.util.spec_from_file_location("vid", sys.argv[1]); vid = importlib.util.module_from_spec(spec); spec.loader.exec_module(vid)
E.configure(vid.CONFIG)
mode = sys.argv[2]
if mode == "stills":
    E.stills([float(x) for x in sys.argv[3].split(",")], os.path.dirname(os.path.abspath(sys.argv[1])))
elif mode == "chunk":
    E.run_frames(sys.argv[3], int(sys.argv[4]), int(sys.argv[5]))
elif mode == "make":
    out = sys.argv[3]; d = os.path.dirname(os.path.abspath(sys.argv[1])); n = int(round(E.DUR * E.FPS)); h = n // 2
    p1 = subprocess.Popen([sys.executable, "-I", os.path.abspath(__file__), sys.argv[1], "chunk", f"{d}/_p1.mp4", "0", str(h)])
    p2 = subprocess.Popen([sys.executable, "-I", os.path.abspath(__file__), sys.argv[1], "chunk", f"{d}/_p2.mp4", str(h), str(n)])
    p1.wait(); p2.wait()
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{d}/_p1.mp4", "-i", f"{d}/_p2.mp4", "-filter_complex", "[0:v][1:v]concat=n=2:v=1:a=0[v]", "-map", "[v]",
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "17", "-pix_fmt", "yuv420p", f"{d}/_v.mp4"], check=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{d}/_v.mp4", "-i", E.WAV, "-filter_complex", f"[1:a]apad=whole_dur={E.DUR}[a]", "-map", "0:v", "-map", "[a]",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-t", str(E.DUR), "-movflags", "+faststart", out], check=True)
