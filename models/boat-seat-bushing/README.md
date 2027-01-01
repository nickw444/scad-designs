# Boat seat bushing

Replacement for the worn plastic bushing between a boat seat and its fixed post. The open end pushes down over the post, the lip rests on top of the post, and the seat tube slides over the outside and clamps.

![Bushing](views/top.png)

| | mm |
| --- | --- |
| Post, outside (measured) | 73.3 |
| Seat tube, inside (measured) | 80.8 |
| Bore, straight all the way up | 73.5 |
| Outside, lowest 20 mm | 80.4 |
| Outside at 40 mm up | 79.2 |
| Outside at the top | 76.0 (old bushing 78.0) |
| Wall | 3.45, thinning to about 1.5 just under the lip |
| Overall height (measured, about) | 70 |
| Lip thickness (measured, about) | 4 |
| Lip opening (measured 57.55) | 57.5 |

Differences from the original:

- The old bushing already tapers: calipers read 80.5 mm at the open end, 79.35 mm midway and 78.0 mm near the lip. The new one follows that shape, then takes off up to 2 mm more diameter over the top 30 mm, because the old one was too tight.
- Eight 3 × 18 mm clamp slots are spaced evenly round the open end. The original has about four, on one side.
- The three upper windows are left out.

All sizes are at the top of [`design.py`](design.py).

![Section](views/section.svg)

## Print

`build/boat-seat-bushing.stl` is already oriented lip down, open end up. It needs no supports.

## Rebuild

```sh
uv run regen boat-seat-bushing
```
