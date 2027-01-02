# El Silbón with Mateo (work in progress, 45-50 s version)
Realistic people instead of toy figures. Done so far: the four characters (Mateo, Rosa, Canela the dog, El Silbón). Not done yet: voice, places, shots, sound.
- `mh.py` reads the data, `human.py` builds a person (shape, skeleton, face shapes, hair, clothes), `chars.py` Mateo, Rosa, El Silbón, `dog.py` Canela, `pose.py` arms, hands, head, eyes, flashlight, `p4.py m|r|c|s|sf SAMPLES` test pictures (c_*.png)
- Data: `npm pack ara3d-data` (1.4.0, MakeHuman assets, CC0 1.0), unpacked; set its path in `mh.py` (`A`). Only the data files are used, not the ara3d program
- Work in /tmp/s6. Fog made with a volume is very slow in Cycles: use something else for the film
