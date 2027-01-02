# FoxESS KH10 fan hood

A slim rain hood with a small front cover for two ordinary 120 × 25 mm fans on top of the inverter. The fans sit on [seewesty's clip-on KH10 fan mount](https://makerworld.com/en/models/2161803-foxess-120mm-fan-mount-kh10-support), printed twice and unmodified. The fans can face either way: pulling air up through the fins, or blowing it down.

It replaces a fan tray below the heatsink, where water running down the fins killed the fans.

![Installed](views/installed.png)
![Fans slide in](views/fans-slide-in.png)

## Print

| Part | Quantity | Source |
| --- | --- | --- |
| `fan-mount.stl` | 2 | `build/`; [seewesty's mount](https://makerworld.com/en/models/2161803-foxess-120mm-fan-mount-kh10-support), see [Credit](#credit) |
| `hood.stl`, `front-cover.stl` | 1 each | `build/` |

The hood is 246 mm wide and prints standing on its back wall, 152 mm tall, without supports. The front cover prints flat on its face. A brim is worthwhile in ASA. Use ASA, or PETG if it's shaded. The mount's author recommends PETG for the mounts, because ASA clips snapped. `foxess-kh10-fan-hood.3mf` is a Bambu Studio project with all the parts.

## Assemble

You need 2 fans and 8 ordinary self-tapping fan screws. Work on a bench.

1. Slide both fans in from the front, under the louvres, facing the way you want. Turn each fan so its cable leaves through the notch in the end wall.
2. Bring the front cover in just below the louvre sill, then lift it so its tongue sits in the groove under the sill. Its tabs go under the fans.
3. Hold the mounts against the underside, with clips pointing down and their two small lips at the front.
4. Drive four fan screws per fan up through the mount and the thin tabs into the fan. The back ones hold the hood and the front ones hold the cover.
5. Press the whole unit onto the fins.
6. Put the fan plugs in a sealed box, with a drip loop in the cable.

The clips only grip by friction. If the site is windy, run a stainless cable tie through the hole in each end wall to something fixed.

To reverse the fans, unclip the unit, take out the eight screws and the front cover, slide the fans out and flip them.

## Where the water goes

A V-shaped ridge on the roof turns most rain out to both ends, where it drops onto the inverter's case and not past the louvres. That matters most blowing down, when the louvres are the intake. Rain landing in front of the ridge still drips off the front lip. Water running down the brick passes behind the hood onto the fins, clear of the fans.

## Which way should the fans blow?

| | Up (sucking) | Down (blowing) |
| --- | --- | --- |
| Modelled heatsink rise | 23 °C | 23 °C |
| Rain | Outflow pushes spray away | Draws fine spray in through the louvres |
| Fan temperature | In the warm exhaust | In cool air |

`airflow.py` can't separate them: it treats flow between the fins as smooth and leaves out the fan's swirl, which may be why the mount's author measured better cooling blowing down. Start with up for rain protection, then compare at a similar output and ambient temperature.

The figures are above a 30 °C ambient, for a load that puts the bare heatsink 55 °C above it. With the fans stopped the estimate is 61–64 °C. The fan curve is generic, and the stopped-fan resistance and leak area around the mounts are assumptions.

The hood stands 60 mm above the fans. In the same model a second louvre blade (about 85 mm) gained 2 °C, and a hood one blade shorter (about 35 mm) lost 4 °C.

## Not yet verified

Nothing has been printed or fitted. Before printing the hood, clip on both mounts and check:

- There's at least 3 mm between the back of the mounts and the brick.
- Both mounts fit edge to edge. The hood holds them at 120.1 mm centres.

Clip grip in wind, and spray through the louvres, are untested.

## Credit

The fan mount is **[FoxESS 120mm fan mount (KH10 support)](https://makerworld.com/en/models/2161803-foxess-120mm-fan-mount-kh10-support) by seewesty**, also on [Printables](https://www.printables.com/model/1529880-foxess-120mm-fan-mount-kh10-support). `build/fan-mount.stl` is their geometry unchanged, only converted from metres to millimetres and turned clips-up for printing. It is also in the Bambu Studio project. It is licensed Creative Commons Attribution-ShareAlike (CC BY-SA), and the converted copy is shared under the same licence. The hood and front cover are original to this project.

## Rebuild

```sh
uv run regen foxess-kh10-fan-hood
```
