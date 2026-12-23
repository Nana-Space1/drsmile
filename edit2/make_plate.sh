#!/bin/bash
# Composite the cut-out doctor over the dental background (with slowly drifting pattern).
# usage: make_plate.sh cut.mp4 mask.mp4 out.mp4
set -e
D="$(dirname "$0")"
# doctor scale keyframes: big (0.86) while the top is empty, small (0.58) under visuals
R(){ echo "($1+($2-$1)*(t-$3)/0.55)"; }
S="if(lt(t\,7.35)\,0.86\,if(lt(t\,7.9)\,$(R 0.86 0.58 7.35)\,if(lt(t\,86.45)\,0.58\,if(lt(t\,87.0)\,$(R 0.58 0.86 86.45)\,if(lt(t\,88.95)\,0.86\,if(lt(t\,89.5)\,$(R 0.86 0.58 88.95)\,0.58))))))"
ffmpeg -v error -y -i "$1" -i "$2" -loop 1 -framerate 30 -i "$D/bgsrc/bg.png" -loop 1 -framerate 30 -i "$D/bgsrc/pat.png" -filter_complex "
[3]format=rgba,split[p1][p2];[p1][p2]vstack,crop=1080:1920:0:'mod(t*14\,1920)'[pat];
[2]format=rgba[bg];[bg][pat]overlay=shortest=1[bgp];
[1]format=gray,erosion,gblur=sigma=1.4[m];
[0]format=rgba[c];[c][m]alphamerge[fg];
[fg]scale=w='2*trunc(540*$S)':h='2*trunc(960*$S)':eval=frame[fgs];
[bgp][fgs]overlay=x='(W-w)/2':y='H-h':eval=frame:shortest=1,format=yuv420p[v]" \
 -map "[v]" -map 0:a -c:v libx264 -crf 16 -preset medium -c:a copy -t 98.55 "$3"
