# Builds index.html from index.src.html: injects transcript words and SFX clips.
import json, sys
words = open(sys.argv[1]).read().strip()
S = {"pop":0.14,"whoosh":0.55,"tick":0.05,"ding":1.4,"riser":0.9,"impact":0.6,"sparkle_src":1.0}
V = {"pop":0.32,"whoosh":0.3,"tick":0.35,"ding":0.28,"riser":0.22,"impact":0.45,"sparkle_src":0.15}
cues = [("impact",0.1),("pop",0.75),("pop",1.6),("whoosh",7.3),("pop",9.4),("tick",12.9),("tick",13.08),("tick",13.26),("pop",14.75),
("whoosh",16.3),("pop",16.8),("pop",17.6),("pop",22.65),("pop",24.05),("whoosh",25.6),("pop",31.9),("pop",33.2),("pop",34.95),("pop",35.75),
("whoosh",37.5),("riser",38.1),("sparkle_src",39.0),("ding",40.1),("whoosh",42.4),("pop",45.6),("whoosh",54.3),("pop",56.3),("pop",62.7),("pop",64.9),
("pop",67.6),("tick",69.6),("tick",69.8),("tick",70.0),("whoosh",70.9),("pop",73.6),("pop",79.4),("riser",82.1),("whoosh",83.0),("ding",84.4),
("whoosh",86.4),("pop",88.95),("pop",89.4),("pop",90.9),("pop",92.0),("whoosh",93.3),("ding",93.7),("tick",95.5),("tick",96.85),("whoosh",98.25),("ding",98.65)]
lines=[]; lanes=[7,8,9]
for i,(n,t) in enumerate(cues):
    lines.append(f'<audio id="sfx{i+1}" src="assets/sfx/{n}.wav" data-start="{t}" data-duration="{S[n]}" data-volume="{V[n]}" data-track-index="{lanes[i%3]}"></audio>')
src=open("src/index.template.html").read().replace("/*WORDS*/",words).replace("<!--SFX-->","\n      ".join(lines))
open("index.html","w").write(src); print("ok",len(cues))
