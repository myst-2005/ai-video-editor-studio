"""Day 3 per-clip fixes, shared by cutlist / render_base / frames_sheet. Checked on frames with readable text
(analysis/frames/orient_a.jpg, orient_b.jpg, mirror_check.jpg)."""
# front-camera selfies are mirrored on the phone -> hflip
FLIP = {"0891","0892","0898","0905","0907","0913","0928","0931","0934","0935","0936","0937","0938","0939","P0904"}
# ffmpeg filters, applied BEFORE the flip.  transpose=1 = 90° clockwise, transpose=2 = 90° counter-clockwise
ROTATE = {"0896": "transpose=1", "0919": "transpose=1", "0927": "transpose=1", "0928": "transpose=1", "0929": "transpose=1",
          "0939": "transpose=2", "0912": "transpose=1,transpose=1", "0936": "transpose=1,transpose=1"}
PIL_ROT = {"transpose=1": -90, "transpose=2": 90, "transpose=1,transpose=1": 180}  # PIL rotate() angles for previews
# still portrait after rotation -> blurred fill in the 16:9 frame
PORTRAIT = {"0924", "0925", "0926"}
def src(c):
    return f"photos/IMG_{c[1:]}.jpg" if c.startswith("P") else f"footage_30fps/IMG_{c}.mp4"
