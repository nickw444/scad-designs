"""Check bed topology, conformal fit, hidden snap engagement and output meshes."""
import json
from pathlib import Path
import trimesh
import numpy as np
from build123d import Compound, Plane, Pos, section
from design import PRESETS, Settings, Shell, ring


def overlap(a,b):
    common=a & b
    return abs(common.volume) if common.solids() else 0


def main():
    report={}
    for name,s in PRESETS.items():
        m=Shell(s); opened=m.opened(); a,b=m.closed_halves(); h=m.closed_hinge()
        assert a.is_valid and b.is_valid and len(a.solids())==len(b.solids())==1, name
        assert opened.is_valid and len(opened.solids())==1, name
        # A failed CAD fuse may silently discard a cup while staying valid.
        assert opened.volume >= a.volume+b.volume-1e-4, f'{name}: cup lost during hinge union' 
        assert abs(opened.bounding_box().min.Z)<1e-5, name
        assert max(opened.bounding_box().size)<256, name
        assert overlap(a,b)<1e-5, f'{name}: closed halves collide'
        assert overlap(a,m.sinker())+overlap(b,m.sinker())<1e-5, f'{name}: sinker clash'
        assert h.distance_to(a)<1e-6 and h.distance_to(b)<1e-6, f'{name}: detached hinge preview'
        for plane in (Plane.YZ,Plane.XZ,Plane.XY.offset(.2)):
            assert section(opened,section_by=plane).faces(), name
        # The bead projects past the entry throat; the final pocket clears it.
        throat=m.r+m.p.tongue+m.p.socket_gap
        entry=m.seam_scaled(ring(throat,throat+.3,.7,.08)) & m.clip_window()
        assert overlap(a,entry)>.001, f'{name}: no retaining undercut'
        assert overlap(a,(Pos(0,0,-.12)*b)&m.clip_window())>.001, f'{name}: catch does not resist withdrawal'
        assert m.p.engagement <= m.p.clearance, f'{name}: no inward flex space'
        closed=Compound(children=[a,b,h]); size=closed.bounding_box().size
        # Profile bounds include the nominal deformed hinge, not just the cups.
        assert size.Y <= 2*m.b+.9001, f'{name}: external projection too large'
        assert size.Z <= 2*m.b*m.sz+1e-4, f'{name}: roof no longer conformal'
        path=Path(__file__).parent/'build'/f'{name}.stl'
        mesh=trimesh.load_mesh(path)
        assert mesh.is_watertight and mesh.is_winding_consistent and mesh.volume>0, name
        assert len(mesh.split())==1, f'{name}: disconnected STL'
        assert abs(mesh.volume-opened.volume)/opened.volume<.015, name
        # Check downward-facing facets around the clip in the actual PRINT
        # orientation. Exclude the separate curved cavity, which needs support.
        xyz,normal=mesh.triangles_center,mesh.face_normals
        upper=(abs(xyz[:,0])<m.p.clip_width/2+.45)&(xyz[:,1]<-m.r-.04)&(xyz[:,2]>.01)&(xyz[:,2]<m.p.clip_length+.1)
        lower=(abs(xyz[:,0])<m.p.clip_width/2+.05)&(xyz[:,1]>m.spacing+m.r+.04)&(xyz[:,2]>.01)&(xyz[:,2]<2.2)
        clip_angles={}
        for region,mask in [('spring',upper),('receiver',lower)]:
            slopes=np.degrees(np.arccos(np.clip(-normal[mask&(normal[:,2]<-.01),2],-1,1)))
            assert len(slopes), f'{name}: missing {region} slope sample'
            assert min(slopes)>=45, f'{name}: unsupported {region} ledge'
            clip_angles[region]=float(min(slopes))
        report[name]={'valid_solid':True,'watertight_stl':True,
                      'closed_sink_clearance':True,'snap_undercut':True,
                      'clip_min_surface_angle_from_bed_deg':clip_angles,
                      'print_bounds_mm':list(opened.bounding_box().size),
                      'closed_bounds_mm':list(size),'internal_supports_required':True}
        print(f'PASS {name}: topology, fit, hidden snap, compact envelope, mesh',flush=True)
    for kwargs in ({'hinge':0},{'wall':.1},{'clearance':-.1},{'engagement':.3}):
        try: Settings(**kwargs).validate()
        except ValueError: pass
        else: raise AssertionError(kwargs)
    (Path(__file__).parent/'build'/'validation.json').write_text(json.dumps(report,indent=2)+'\n')

if __name__=='__main__': main()
