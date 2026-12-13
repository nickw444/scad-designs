"""Shaded previews and exact B-rep cross-sections (also rasterized for review)."""
import os
import json
from pathlib import Path
import sys
import tempfile
os.environ.setdefault('XDG_CACHE_HOME',str(Path(tempfile.gettempdir())/'sinker-cache'))
os.environ.setdefault('MPLCONFIGDIR',str(Path(tempfile.gettempdir())/'sinker-mpl'))
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'tools'))
import cairosvg
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from build123d import Compound, Plane, section
from cad_assembly import Assembly, Component
from cad_render_shaded import render_assembly
from cad_sections_build123d import section_svg
from design import PRESETS, Shell

OUT=Path(__file__).parent/'views'
PALETTE={'shell':'#2b9ca5','sinker':'#a6abb5','hinge':'#eda84c'}

class RenderDetail:
    """Finer tessellation for these small rounded parts; CAD stays analytic."""
    def __init__(self, shape): self.shape=shape
    def tessellate(self, *args): return self.shape.tessellate(.025,.12)


def render():
    OUT.mkdir(exist_ok=True)
    profiles={}
    for name in ('ball-4','bean-3'):
        model=Shell(PRESETS[name]); a,b=model.closed_halves()
        profiles[name]=list(Compound(children=[a,b,model.closed_hinge()]).bounding_box().size)
        for view, components, camera in (
            ('print', [Component('shell','shell',model.opened())], (60,-90,80)),
            ('inside', [Component('shell','shell',model.opened())], (60,-90,-100)),
            ('closed', [Component('a','shell',a),Component('b','shell',b),
                        Component('hinge','hinge',model.closed_hinge())], (60,-90,65)),
            ('hinge', [Component('a','shell',a),Component('b','shell',b),
                       Component('hinge','hinge',model.closed_hinge())], (60,90,45)),
            ('loaded-cutaway', [Component('shell','shell',a),
                                  Component('lead','sinker',model.sinker())], (60,-90,-70))):
            render_assembly(Assembly(tuple(Component(c.name,c.part_name,RenderDetail(c.shape)) for c in components)),OUT/f'{name}-{view}.png',
                            camera=camera,look_at=(0,model.spacing/2 if view in ('print','inside') else 0,0),
                            title=f'{name} | {view} | mm',palette=PALETTE,width=1200,height=900)
        for axis,level in (('yz',0),('xz',0),('xy',.2)):
            path=OUT/f'{name}-section-{axis}.svg'
            section_svg(model.opened(),axis,level,path)
            cairosvg.svg2png(url=str(path),write_to=str(path.with_suffix('.png')),scale=2)
        # Draw exact section contours of the *closed* B-reps, with the actual
        # nominal sinker separately coloured. No hand-drawn surrogate profiles.
        fig,axes=plt.subplots(1,2,figsize=(13,7))
        for ax,(plane,label) in zip(axes,((Plane.YZ.offset(.001),'YZ (X=0.001): hinge and closure'),(Plane.XZ,'XZ: line passage'))):
            for shape,color in ((a,'#147f89'),(b,'#147f89'),(model.closed_hinge(),'#c48120'),(model.sinker(),'#8c929b')):
                cut=section(shape,section_by=plane)
                for wire in cut.wires():
                    xyz=[wire.position_at(i/240) for i in range(241)]
                    x=[v.Y if label.startswith('YZ') else v.X for v in xyz]
                    z=[v.Z for v in xyz]
                    ax.plot(x,z,color=color,lw=1)
            ax.set(aspect='equal',xlabel='Y (mm)' if label.startswith('YZ') else 'X (mm)',ylabel='Z (mm)',title=label)
            ax.grid(alpha=.2)
            if label.startswith('YZ'):
                half_width=model.s.width/2
                dim_z=model.s.thickness/2+1.8
                ax.annotate('',xy=(-half_width,dim_z),xytext=(half_width,dim_z),
                            arrowprops={'arrowstyle':'<->','color':'#69717b'})
                ax.text(0,dim_z+.5,f'{model.s.width:g} mm nominal width',ha='center',fontsize=9)
            else:
                ax.annotate(f'{model.p.line_diameter:g} mm line bore',xy=(0,0),
                            xytext=(0,3),ha='center',fontsize=9,
                            arrowprops={'arrowstyle':'->','color':'#69717b'})
        for ax in axes:
            ax.set_ylim(-model.b*model.sz-1.2, max(model.b*model.sz+1.2,model.s.thickness/2+3.5))
        fig.suptitle(f'{name}: exact closed sections | wall {model.p.wall} | width-radial clearance {model.p.clearance}\n'
                     'Teal: shell; grey: sinker; gold: nominal folded hinge')
        fig.tight_layout(); fig.savefig(OUT/f'{name}-closed-sections.png',dpi=160); plt.close(fig)
        fig,ax=plt.subplots(figsize=(9,6))
        for shape,color in ((a,'#147f89'),(b,'#c48120')):
            for wire in section(shape,section_by=Plane.YZ.offset(.001)).wires():
                xyz=[wire.position_at(i/500) for i in range(501)]
                ax.plot([v.Y for v in xyz],[v.Z for v in xyz],color=color,lw=1.8)
        ax.set(xlim=(-model.b-.65,-model.r+.25),ylim=(-.5,2.7),aspect='equal',
               xlabel='Y (mm)',ylabel='Z (mm)',title=f'{name}: recessed snap section (YZ, X=0.001)' )
        fig.text(.06,.85,f'Engagement: {model.p.engagement:.2f} mm\nSocket clearance: {model.p.socket_gap:.2f} mm\nTongue: {model.p.tongue:.2f} mm\nOverlap: {model.lip:.2f} mm',
                va='top',fontsize=10)
        ax.grid(alpha=.2);fig.tight_layout()
        fig.savefig(OUT/f'{name}-snap-detail.png',dpi=170);plt.close(fig)
        print(f'Rendered {name}',flush=True)
    baseline=json.loads((OUT.parent/'reference-v1.json').read_text())['presets']
    fig,ax=plt.subplots(figsize=(8,5))
    axes=[ax] # Only ball-4 retains the same nominal sinker as the frozen baseline.
    for ax,(name,now) in zip(axes,[("ball-4",profiles["ball-4"])]):
        before=baseline[name]['closed_bounds_mm']
        ax.barh([-.18,.82,1.82],before,height=.34,color='#a5acb7',label='Original strap + cone')
        ax.barh([.18,1.18,2.18],now,height=.34,color='#2b9ca5',label='Recessed snap + rounded cup')
        for i,(old,new) in enumerate(zip(before,now)):
            ax.text(old+.2,i-.18,f'{old:.1f}',va='center',fontsize=9)
            ax.text(new+.2,i+.18,f'{new:.1f}',va='center',fontsize=9)
        ax.set(yticks=[0,1,2],yticklabels=['Along line X','Seam width Y','Height Z'],
               xlim=(0,31),xlabel='Closed envelope (mm)',title=name)
        ax.invert_yaxis()
    fig.suptitle('Ball-4 external dimensions: original vs compact revision')
    fig.legend(*axes[0].get_legend_handles_labels(),loc='upper center',bbox_to_anchor=(.5,.92),ncol=2,fontsize=9)
    fig.text(.5,.02,'Current bounds include the nominal folded hinge; original bounds omit its unmodelled loop. Current cavity clearance is larger. Geometric comparison, not a drag prediction.',ha='center',fontsize=8)
    fig.tight_layout(rect=(0,.06,1,.85));fig.savefig(OUT/'profile-comparison.png',dpi=160);plt.close(fig)

if __name__=='__main__': render()

