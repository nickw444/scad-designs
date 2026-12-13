# SCAD designs

Parametric OpenSCAD source for printable designs, with reusable geometry kept separate from model-specific dimensions.

## Layout

```text
models/                      Project families and printable entry points
  10-inch-rack/              Rack projects and their shared geometry
  stitch-guides/             Entries and their project-local shared geometry
  */build/                   Committed STL outputs beside each project
```

Model entry points own their measured dimensions, MakerWorld-facing parameters, preview orientation, and final render call. Shared geometry stays beside its project or project family unless it genuinely serves unrelated designs. Ready-to-print STL exports are committed in each project's local `build/` directory and can be regenerated with `make render`.

## Models

| Model | Entry point | Rendered outputs |
| --- | --- | --- |
| [NBN NTD rack mounts, 0/1/4/6 keystones](https://makerworld.com/en/models/3237154-nbn-ntd-10-inch-rack-mount-with-keystones-cm8200b) | `models/10-inch-rack/nbn-ntd/` | four unnumbered mount variants |
| [UCG Ultra + four keystones](https://makerworld.com/en/models/3237102-1u-ucg-ultra-max-10-inch-rack-mount-4x-keystones) | `models/10-inch-rack/ucg-ultra-4-keystone/ucg-ultra-4-keystone.scad` | assembled STL |
| [Numbered ten-port ⅔U patch panel](https://makerworld.com/en/models/3237051-10-port-2-3u-keystone-patch-panel-for-10-inch-rack) | `models/10-inch-rack/10-port-two-thirds-u-patch-panel/10-port-two-thirds-u-patch-panel.scad` | panel and label STLs |
| [Parametric sous-vide pot lid](https://makerworld.com/en/models/3072514-sous-vide-pot-lid-cover-for-240mm-pot) | `models/sous-vide-pot-lid/sous-vide-pot-lid.scad` | pot-lid STL |
| Sewing stitch guides | `models/stitch-guides/` | four labelled guide STLs |
| [UniFi G5 PTZ soffit mount](https://makerworld.com/en/models/3095613-unifi-g5-ptz-soffit-ceiling-mount#profileId-3488652) | `models/unifi-g5-ptz-soffit-mount/unifi-g5-ptz-soffit-mount.scad` | three carriers and ceiling flange |
| [Tesla trunk hook with M6 nut trap](https://makerworld.com/en/models/3237225-tesla-trunk-hook-with-captured-m6-nut) | `models/tesla-hook/tesla-hook.scad` | nut-retained trunk hook |
| [Flush tablet wall mount](https://makerworld.com/en/models/1693448-super-minimal-frameless-tablet-ipad-wall-mount#profileId-1795300) | `models/tablet-mount/tablet-mount.scad` | legacy, Australian, European/UK, and US housings with round/flat cable channels and matching cleats |
| [Sonos Era 100 ceiling mount](https://makerworld.com/en/models/3456696-sonos-era-100-flush-recessed-ceiling-mount#profileId-3943980) | `models/sonos-era-100-ceiling-mount/build.py` | modular build123d parts, assembly, and measured views |
| [Door relief vent](models/door-relief-vent/README.md) | `models/door-relief-vent/build.py` | parametric through-door louvre vent sized against a fan curve, CFD-optimised blades; default pair of one-piece 233 × 100 mm vents for 33–45 mm doors, six self-tapped M3 fixings each with recessed heads |
| [Fold-flat sinker shells](models/sinker-shells/README.md) | `models/sinker-shells/build.py` | 19 compact ball/bean build123d shells with integral hinges, recessed seam snaps and exact section views |
| [Fish lip gripper](models/fish-lip-gripper/README.md) | `models/fish-lip-gripper/build.py` | support-free PETG thumb-slide lip gripper: cam-slot hub with a non-back-drivable locking dwell and detent, and a beak driven through a TPU 95A buckling strut that caps the clamp at about 13 N; 5 mm blade and square hook in the mouth, holds small fish (simulated chin pull-out); no scissoring or pinch points; six parts, five M3 × 10 bolts into heat-set inserts; floats |
| [Fish lip gripper, spring-loaded](models/fish-lip-gripper-spring-loaded/README.md) | `models/fish-lip-gripper-spring-loaded/build.py` | support-free squeeze-to-open lip grip: one PETG lever (trigger, riser, upper jaw) on a butt pivot, closed by a printed TPU 95A band; fixed lower jaw takes the fish's weight; 6 mm jaw in the mouth; four M3 × 10 bolts into heat-set inserts |
| [Fishing line spooler / stripper](models/line-spooler/README.md) | `models/line-spooler/build.py` | table-clamped PETG spooler with one spindle. A spiral-cam dial presses a flexure brake on a drum to hold a filler spool taut while you fill a reel. The 8 mm hex stub takes a drill or the printed crank to strip a reel onto swappable printed spools. Support-free; M3 bolts and heat-set inserts only |

Open an entry point in OpenSCAD to use the Customizer. For numbered designs, choose `assembled` for previewing or export `panel` and `labels` separately for aligned multi-material parts.

## Render

OpenSCAD 2021.01 or newer is required.

```sh
make render
make preview
```

These commands render all production STLs and compact project-local PNG previews. Running `make` produces both. Set `OPENSCAD=/path/to/OpenSCAD` when the executable is not on `PATH`; the Makefile also detects the standard macOS application bundle.

## Python CAD tools

Build123d models and the reusable scripts in `tools/` use one repository-root virtual environment. [`pyproject.toml`](pyproject.toml) and `uv.lock` define its dependencies:

```sh
uv sync
uv run regen --list
uv run regen sonos-era-100-ceiling-mount
uv run regen sonos-era-100-ceiling-mount --only views
```

`regen` handles build123d projects that have a `regenerate.toml` manifest. It runs that project's STL build, checks, and view scripts in order; `--only build`, `--only checks`, `--only views`, and `--dry-run` narrow the work. Add the same manifest to a future build123d project to make it available through this command. OpenSCAD and older CadQuery projects retain their existing build commands.

## Adding a model

1. Create `models/<project-name>/` with the printable entry point and project-local helpers.
2. Move a helper to the project-family root only when multiple related projects consume it.
3. Keep measured dimensions and documented Customizer controls in that entry point.
4. Add a deterministic render target before publishing.
5. Write STLs only. Print projects (`.3mf`) are set up by hand in Bambu Studio and committed as-is; builds never generate or edit them. After a rebuild, reload the STLs into the project. See [AGENTS.md](AGENTS.md).

The initial rack geometry came from Spencer Owen's [10-Inch-Rack-OpenSCAD](https://github.com/spuder/10-Inch-Rack-OpenSCAD) project. It has been specialised and rewritten around these three designs, while retaining the upstream attribution and MIT license in `LICENSES/10-inch-rack-openscad-MIT.txt`.
