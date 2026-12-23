# Builds index.html from src/index.template.html: injects transcript words and SFX clips.
import json, sys
words = open(sys.argv[1]).read().strip()
S = {"pop":0.14,"whoosh":0.55,"tick":0.05,"ding":1.4,"riser":0.9,"impact":0.6,"sparkle_src":1.0}
V = {"pop":0.32,"whoosh":0.28,"tick":0.35,"ding":0.26,"riser":0.2,"impact":0.42,"sparkle_src":0.15}
cues = [("impact",0.05),("pop",0.55),("whoosh",0.9),("whoosh",1.7),("ding",2.5),("whoosh",3.15),("pop",3.35),
("whoosh",4.95),("pop",5.3),("pop",8.1),("tick",9.2),
("whoosh",10.3),("pop",10.6),("sparkle_src",12.1),("pop",12.3),("pop",14.0),
("whoosh",15.05),("pop",15.25),("tick",16.3),("tick",16.78),("tick",17.26),("tick",17.74),("tick",18.22),("impact",21.6),("pop",24.1),
("pop",28.6),("ding",32.55),("impact",33.25),
("whoosh",34.25),("pop",34.4),("impact",36.65),("pop",40.8),("pop",42.6),
("whoosh",43.45),("pop",44.45),("pop",46.8),("ding",49.0),
("whoosh",50.15),("riser",50.5),("whoosh",51.3),("ding",52.5),
("whoosh",53.8),("tick",55.7),
("whoosh",59.0),("pop",60.18),("pop",61.3),("ding",61.75),
("whoosh",62.3),("pop",63.1),("pop",64.2),
("whoosh",65.45),("pop",67.5),("impact",69.2),("pop",69.9),
("whoosh",71.35),("pop",73.3),("pop",74.9),
("whoosh",75.85),("ding",76.6),("whoosh",78.05),("ding",78.4)]
lines=[]; lanes=[7,8,9]
for i,(n,t) in enumerate(cues):
    lines.append(f'<audio id="sfx{i+1}" src="assets/sfx/{n}.wav" data-start="{t}" data-duration="{S[n]}" data-volume="{V[n]}" data-track-index="{lanes[i%3]}"></audio>')
src=open("src/index.template.html").read().replace("/*WORDS*/",words).replace("<!--SFX-->","\n      ".join(lines))
open("index.html","w").write(src); print("ok",len(cues))
