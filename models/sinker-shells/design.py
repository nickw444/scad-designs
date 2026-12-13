"""One-piece, bed-down sinker clamshells. Units: mm. Z=0 is the seam/bed."""
from dataclasses import dataclass
import json
from pathlib import Path
from build123d import (Align, Box, Cone, Cylinder, Pos, Rot, Sphere, Plane, Polygon, extrude)

MIN = (Align.CENTER, Align.CENTER, Align.MIN)

@dataclass(frozen=True)
class Sinker:
    kind: str
    size: str
    weight: float
    length: float
    width: float
    thickness: float
    estimated: bool = False

@dataclass(frozen=True)
class Settings:
    wall: float = 0.8
    clearance: float = 0.6  # width-radial; scales with bean aspect ratios
    hinge: float = 0.4
    hinge_gap: float = 1.6
    line_diameter: float = 2.4
    overlap: float = 1.2
    tongue: float = 0.5
    socket_gap: float = 0.1
    engagement: float = 0.1
    clip_width: float = 3.0
    clip_length: float = 2.5

    def validate(self):
        if not (0.8 <= self.wall <= 2 and 0 <= self.clearance <= 1):
            raise ValueError('wall must be 0.8–2 mm and radial clearance 0–1 mm')
        if not (0.2 <= self.hinge <= 0.4 and self.hinge_gap >= 1.2):
            raise ValueError('hinge must be 0.2–0.4 mm; hinge gap >=1.2 mm')
        if not (1.1 <= self.overlap <= 1.5 and .4 <= self.tongue <= .6):
            raise ValueError('overlap 1.1–1.5 mm; tongue 0.4–0.6 mm')
        if not (.08 <= self.socket_gap <= .2 and .05 <= self.engagement <= .15):
            raise ValueError('socket gap .08–.2 mm; engagement .05–.15 mm')
        if self.wall < self.tongue+self.socket_gap+self.engagement+.099999:
            raise ValueError('wall leaves less than .4 mm behind the snap pocket')
        if self.clearance < self.engagement:
            raise ValueError('cavity clearance must accommodate inward snap deflection')
        if not (2 <= self.clip_width <= 4 and 2.2 <= self.clip_length <= 3):
            raise ValueError('clip width 2–4 mm; clip length 2.2–3 mm')
        if not (1 <= self.line_diameter <= 4):
            raise ValueError('line diameter must be 1–4 mm')

# Published diameters, Dave's Tackle Bag; masses are supplier labels, not CAD density.
BALLS = [('00',2,7), ('0',4,8.5), ('1',7,10), ('2',10,12),
         ('3',15,14), ('4',20,16), ('4A',29,18), ('5',37,20),
         ('6',47,21), ('7',65,23), ('8',80,24.5), ('9',95,26),
         ('9A',115,27), ('10',130,29)]
PRESETS = {f'ball-{n}': Sinker('ball', n, w, d, d, d) for n,w,d in BALLS}
# Estimated VIVA-family dimensions: chart-derived L/W and mass-inferred T.
# Keep the research record as the single source for all five bean presets.
BEAN_REFERENCE = json.loads((Path(__file__).parent/'research'/'viva-nominals.json').read_text())
for row in BEAN_REFERENCE['beans']:
    n = str(row['size'])
    PRESETS[f'bean-{n}'] = Sinker('bean', n, row['supplier_mass_g'],
                                *row['working_LWT_mm'], estimated=True)


def block(x, y, z, dx, dy, dz):
    return Pos(x,y,z) * Box(dx,dy,dz,align=MIN)


def ring(inner, outer, z, height):
    return Pos(0,0,z)*(Cylinder(outer,height,align=MIN)-Cylinder(inner,height,align=MIN))


class Shell:
    def __init__(self, sinker, settings=None):
        settings = settings or Settings(clearance=0.5 if sinker.kind=='bean' else 0.6)
        settings.validate()
        if sinker.kind not in ('ball','bean') or min(sinker.length,sinker.width,sinker.thickness)<6:
            raise ValueError('ball/bean dimensions must be >=6 mm')
        if sinker.length < sinker.width or sinker.thickness > sinker.width:
            raise ValueError('require length >= width >= thickness')
        self.s, self.p = sinker, settings
        self.r = sinker.width/2 + settings.clearance
        self.sx = sinker.length/sinker.width
        self.sz = sinker.thickness/sinker.width
        self.radial_wall = settings.wall/self.sz
        self.b = self.r+self.radial_wall
        self.lip = settings.overlap
        self.hinge_y = self.b-.15
        self.spacing = 2*self.hinge_y+settings.hinge_gap

    def scaled(self, shape):
        return shape.scale((self.sx,1,self.sz))

    def seam_scaled(self, shape):
        return shape.scale((self.sx,1,1))

    def envelope(self):
        return self.scaled(Sphere(self.b))

    def cavity(self):
        return self.scaled(Sphere(self.r))

    def ports(self):
        # Keep the top of the exit clear of the collar edge to avoid a
        # tangential zero-thickness seam at default overlap = bore radius.
        radius=self.p.line_diameter/2
        port=Rot(Y=90)*Cylinder(radius,4*self.b*self.sx)
        return port.scale((1,1,max(1,(self.lip+.05)/radius)))

    def clip_window(self):
        # Only the seam opposite the hinge carries an undercut.
        return block(0,-self.b,0,self.p.clip_width,2*self.b,5)

    def bead(self):
        p=self.p
        neck=self.r+p.tongue
        tip=neck+p.socket_gap+p.engagement
        # Tapered lead-in faces the approaching lower collar; the flat
        # shoulder at Z=.8 resists withdrawal after the tooth reaches the pocket.
        tooth=Pos(0,0,.35)*Cone(neck,tip,.45,align=MIN)
        tooth-=Pos(0,0,.3)*Cylinder(neck,.6,align=MIN)
        return self.seam_scaled(tooth) & self.clip_window()

    def catch_pocket(self):
        """Recess with a sloped roof in bed orientation, flat retaining ledge."""
        p=self.p
        throat=self.r+p.tongue+p.socket_gap
        depth=p.engagement+.06
        # Lower cup prints inverted: closed-Z .29 is the pocket's PRINT roof.
        # Return to the throat over >=1.5x the radial depth, avoiding a flat
        # inward step. Keep the opposite ledge at Z=.86 for snap retention.
        ramp=1.5*depth
        outside=Pos(0,0,.29)*Cone(throat,throat+depth,ramp,align=MIN)
        outside+=Pos(0,0,.29+ramp)*Cylinder(throat+depth,.57-ramp,align=MIN)
        recess=outside-Pos(0,0,.28)*Cylinder(throat,.59,align=MIN)
        return self.seam_scaled(recess) & self.clip_window()

    def upper(self):
        p=self.p
        body=(self.envelope()-self.cavity()) & block(0,0,0,5*self.b*self.sx,5*self.b,3*self.b)
        # Neck nests entirely inside the lower shell's shallow seam collar.
        cut=ring(self.r+p.tongue,self.b+2,-.01,self.lip+.02)
        # Blend the neck back into the cup above the mating collar. A flat
        # radial step here also produced supports beside the spring tongue.
        neck=self.r+p.tongue
        height=1.5*(self.b+.02-neck)
        blend=Pos(0,0,self.lip+.01)*(Cylinder(self.b+2,height,align=MIN)
                -Cone(neck,self.b+.02,height,align=MIN))
        toe=Cylinder(self.b+2,.3,align=MIN)-Cone(neck-.15,neck,.3,align=MIN)
        body-=self.seam_scaled(cut+blend+toe)
        body+=self.bead()
        # Side reliefs turn the hidden tooth into a cantilever spring.
        for x in (-p.clip_width/2-.2,p.clip_width/2+.2):
            # A pointed roof closes the .4 mm slot progressively; no flat
            # bridge over a spring slot to attract automatic supports.
            profile=Plane.XZ*Polygon((x-.2,0),(x+.2,0),
                (x+.2,p.clip_length-.3),(x,p.clip_length),
                (x-.2,p.clip_length-.3),align=None)
            body-=extrude(profile,amount=2*self.b)
        # Leave room for the opposing hinge landing at the overlapped seam.
        body-=block(0,self.b,self.lip-p.hinge-.05,4.2,3,self.p.hinge+.1)
        # Hinge root stays inside the outside silhouette except for .15 mm.
        body+=block(0,self.hinge_y-.4,0,3,1.1,p.hinge)
        # Heal OCCT edge tolerances where the line bore crosses the seam.
        return (body-self.cavity()-self.ports()).fix()

    def lower_closed(self):
        p=self.p
        body=(self.envelope()-self.cavity()) & block(0,0,-3*self.b,5*self.b*self.sx,5*self.b,3*self.b)
        throat=self.r+p.tongue+p.socket_gap
        # Bevel both ends of the narrow belt to remove a projecting flange.
        outside=Cone(self.b,self.b+.36,.2,align=MIN)
        outside+=Pos(0,0,.2)*Cylinder(self.b+.36,self.lip-.4,align=MIN)
        outside+=Pos(0,0,self.lip-.2)*Cone(self.b+.36,self.b+.2,.2,align=MIN)
        # In bed orientation this inner edge grows inward. Blend both sides
        # of the collar/body junction instead of a .6 mm horizontal shelf.
        join_radius=throat-.15
        hole=Cone(join_radius,throat,.29,align=MIN)
        hole+=Pos(0,0,.29)*Cylinder(throat,self.lip-.28,align=MIN)
        collar=outside-hole
        body+=self.seam_scaled(collar)
        blend_height=1.5*(join_radius-(self.r-.15))
        relief=Pos(0,0,-blend_height)*Cone(self.r-.15,join_radius,blend_height,align=MIN)
        body-=self.seam_scaled(relief)
        # Hinge lands replace the overlapping collar locally.
        body-=block(0,self.b,0,3.2,3,self.lip+.01)
        # Local catch pocket with clearance around the tooth in the latched state.
        body-=self.catch_pocket()
        body+=block(0,self.hinge_y-.4,self.lip-p.hinge,4,1.1,p.hinge)
        # Heal OCCT edge tolerances where the line bore crosses the seam.
        return (body-self.cavity()-self.ports()).fix()

    def halves(self):
        # Both mouths lie at bed Z=0; the lower cup's cavity centre is higher.
        # This produces overlap when folded without any below-bed snap teeth.
        return self.upper(), Pos(0,0,self.lip)*Rot(X=180)*self.lower_closed()

    def hinge(self):
        return block(0,self.spacing/2,0,3,self.p.hinge_gap+.6,self.p.hinge)

    def opened(self):
        a,b=self.halves()
        b = Pos(0,self.spacing,0)*b
        h = self.hinge()
        # OCCT's union order can matter for thin curved seams. Accept only
        # a connected valid result that preserves both cup volumes.
        for join in (lambda: a.fuse(b,h), lambda: (a+h)+b,
                     lambda: (b+h)+a, lambda: (a+b)+h):
            try:
                result = join().fix()
                if (result.is_valid and len(result.solids())==1
                        and result.volume >= a.volume+b.volume-1e-4):
                    return result
            except ValueError:
                continue
        raise ValueError('CAD hinge union failed; adjust clearance slightly and rebuild')

    def closed_halves(self):
        return self.upper(), self.lower_closed()

    def closed_hinge(self):
        # Nominal U-bend illustration, included in external-envelope checks.
        # Its two ends meet the actual .4 mm hinge roots at Z=0 and Z=overlap.
        radius=(self.lip-self.p.hinge)/2
        outside=Rot(Y=90)*Cylinder(radius+self.p.hinge/2,3)
        inside=Rot(Y=90)*Cylinder(radius-self.p.hinge/2,3)
        bend=Pos(0,self.hinge_y,self.lip/2)*(outside-inside)
        return bend & block(0,self.hinge_y+2,self.lip/2-2,5,4,4)

    def sinker(self):
        s=self.s
        body=Sphere(s.width/2).scale((self.sx,1,self.sz))
        return body-Rot(Y=90)*Cylinder(self.p.line_diameter/2,4*self.b*self.sx)
