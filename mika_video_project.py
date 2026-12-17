import sys, os, subprocess

if len(sys.argv) < 2:
    print("Nutzung: python3 mika_video_project.py <pfad_zum_video.mp4>")
    sys.exit(1)

video_path = sys.argv[1]
out_dir = "/home/nick/mika_v2/video_frames"
os.makedirs(out_dir, exist_ok=True)

subprocess.run([
    "ffmpeg", "-y", "-i", video_path,
    "-vf", "fps=5,scale=1024:512",
    f"{out_dir}/frame_%04d.jpg"
], check=True)

with open("/home/nick/mika_v2/mika_moon_3d.mtl", "w") as m:
    m.write(f"newmtl MoonSurface\nmap_Kd {out_dir}/frame_0001.jpg\n")

print(f"Video-Frames bereit in {out_dir} & mit mika_moon_3d.obj verknuepft!")
