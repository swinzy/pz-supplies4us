# Pictures and models

Everything here was made from scratch for this mod, with these scripts for Blender 5.3 and Python. No game art is used.

The planes and their scripts are under the MIT licence. **`brand/` and the pictures it makes are not:** see
[LICENSE-ARTWORK.md](../LICENSE-ARTWORK.md).

## The plane wrecks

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

## The poster and the icon

```bash
blender -b -P art/brand/poster_scene.py -- <folder of the parts above> scene.png 1024 64
python3 art/brand/poster.py scene.png preview.png        # also 42/poster.png
blender -b -P art/brand/icon_shapes.py -- <folder>
python3 art/brand/icon.py <folder> icon.png              # 42/icon.png
```

`brand/letters.py` has the pixel letters of the title.
