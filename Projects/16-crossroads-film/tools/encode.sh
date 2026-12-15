#!/bin/bash
# run from the project folder: frames + sound/master.wav -> export
ffmpeg -y -v error -framerate 30 -i frames/f%04d.png -i sound/master.wav -map 0:v -map 1:a -vf "scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int,format=yuv420p,setsar=1" -c:v libx264 -preset slow -crf 16 -profile:v high -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv -c:a aac -b:a 256k -ar 48000 -t 29.7 -movflags +faststart export/CrossRoads_Film_9x16.mp4
