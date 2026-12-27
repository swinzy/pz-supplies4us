# The plane wrecks

The models and textures were made from scratch for this mod, with these scripts for Blender 5.3. No game art is used.

```bash
blender -b -P art/export.py -- <output folder>    # the parts as .fbx and .png
blender -b -P art/preview.py -- <output folder>   # a picture of them, seen as in the game
```

- `plane.py`, `recon.py`: the shapes. One unit is one square of the map.
- `weather.py`: paints wear, dirt and soot.
- `export.py`: lays the parts on the ground, bakes the textures and prints where engines and broken wings are, for the
  fires in `Supplies4UsPlanes.lua`.

| Output | In the mod |
|---|---|
| `front`, `tail` | `Supplies4Us_TransportFront`, `Supplies4Us_TransportTail` |
| `wing_a`, `wing_b` | `Supplies4Us_TransportWingLeft`, `Supplies4Us_TransportWingRight` |
| `recon`, `recon_wing` | `Supplies4Us_Recon`, `Supplies4Us_ReconWing` |

The game reads only the first mesh of a file, so each part has one material. The names of the vehicles are saved in
worlds: never change them.
