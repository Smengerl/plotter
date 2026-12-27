# G-code pen plotter

## Exporting the print files

`print/stl`, `print/png` and `print/zsb` are generated from the Fusion design `Plotter_V2` with the
[AutoExporter](https://github.com/Smengerl/fusion-exporter), expected next to this repository. Never edit them by hand.
**Whenever something changes in Fusion that shows in a part or a picture, export again.**

With `Plotter_V2` open and active in Fusion, run from the root of this repository (takes about 4 minutes):

```bash
../fusion-exporter/fusion_export.py --doc Plotter_V2 export --out print \
    --width 800 --height 600 --visual shaded_edges --no-render --no-zsb --no-full
```

Expected result: the 23 STL files and part pictures listed in `BOM.md`.

### Not reproduced by this command

`print/zsb/` (overview and assembly pictures): they depend on what is visible in the design. Do not overwrite them
until the visibility is set up.

### Settings in the Fusion design

- The 23 printed parts have a print bed face.
- **Still open** (not saved in the design yet): the bought and mirrored parts, whose names start with `_`, have to be
  excluded from print (`fusion_export.py --doc Plotter_V2 exclude <names> --save`). Until then the export also writes
  them as `_*.stl` / `_*.png`: delete those before committing. Remove this item once done.

### After the export

- Look at the pictures, then check `git diff --stat`.
- Compare the hardware in `BOM.md` with `fusion_export.py --doc Plotter_V2 bom`.
- If an STL changed, slice it again and update weight and print time in `BOM.md`.
