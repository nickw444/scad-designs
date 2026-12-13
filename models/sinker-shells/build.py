"""Export bed-oriented one-piece STL presets."""
import argparse
import json
import trimesh
from dataclasses import asdict, replace
from pathlib import Path
from build123d import export_stl
from design import PRESETS, Settings, Shell


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('presets',nargs='*',help='default: all ball and bean presets')
    parser.add_argument('--dimensions',type=float,nargs=3,metavar=('L','W','T'),help='measured dimensions; requires one preset')
    parser.add_argument('--clearance',type=float,default=None,help='width-radial cavity clearance in mm (scales with bean aspect ratios)')
    parser.add_argument('--wall',type=float,default=.8)
    args=parser.parse_args()
    names=args.presets or list(PRESETS)
    if set(names)-PRESETS.keys(): parser.error('unknown preset')
    if args.dimensions and len(names)!=1: parser.error('--dimensions requires exactly one preset')
    out=Path(__file__).parent/'build'; out.mkdir(exist_ok=True)
    records={}
    for name in names:
        s=PRESETS[name]
        if args.dimensions:
            s=replace(s,length=args.dimensions[0],width=args.dimensions[1],thickness=args.dimensions[2],estimated=False)
        p=Settings(wall=args.wall,clearance=args.clearance if args.clearance is not None else (0.5 if s.kind=='bean' else 0.6))
        model=Shell(s,p)
        part=model.opened()
        if not part.is_valid or len(part.solids())!=1: raise ValueError(f'{name}: disconnected/invalid shell')
        if max(part.bounding_box().size)>256: raise ValueError(f'{name}: exceeds 256 mm bed')
        tag=f'{name}-measured' if args.dimensions else name
        export_stl(part,str(out/f'{tag}.stl'),tolerance=.025,angular_tolerance=.1)
        # Remove only duplicate/zero-area facets at analytic sphere poles.
        # No hole filling: fail if the cleaned export is not closed/connected.
        mesh=trimesh.load_mesh(out/f'{tag}.stl')
        mesh.process(validate=True)
        if not mesh.is_watertight or len(mesh.split())!=1:
            raise ValueError(f'{tag}: non-watertight STL')
        mesh.export(out/f'{tag}.stl')
        records[tag]={'sinker':asdict(s),'settings':asdict(p),'cavity_dimensions_mm':[2*model.r*model.sx,2*model.r,2*model.r*model.sz],'bounds_mm':list(part.bounding_box().size),'volume_mm3':part.volume}
        print(f'{tag}: one valid solid; {part.bounding_box().size}',flush=True)
    # Never overwrite the complete preset catalogue with a partial/custom build.
    manifest='catalogue.json' if not args.presets else 'last-build.json'
    (out/manifest).write_text(json.dumps(records,indent=2)+'\n')

if __name__=='__main__': main()
