"""Four flat-printed pear rim segments with curved 30 mm in-plane sockets."""

from math import hypot

import numpy as np
from build123d import Align, Box, Cylinder, Face, Pos, Wire, extrude, loft

from fasteners import M3_INSERT_PILOT_DEPTH, M3_INSERT_PILOT_RADIUS

SEGMENTS = 4
RIM_WIDTH = 10.5
RIM_HEIGHT = 10.0
TOP_BEVEL = 2.0
BOTTOM_BEVEL = 1.2
LAP_LENGTH = 30.0
LAP_WIDTH = 6.6
LAP_HEIGHT = RIM_HEIGHT - TOP_BEVEL
LAP_FIT = 0.12
LOWER_CURVE = ((10, -160), (10, -130), (55, -105), (95, -75))
SIDE_CURVE = ((95, -75), (135, -45), (200, 15), (200, 85))
TOP_FLAT_HALF_WIDTH = 70.0
CROWN_CURVE = ((200, 85), (200, 200), (155, 255),
               (TOP_FLAT_HALF_WIDTH, 255))
FIRST_ARC = 307.5


def _bezier(points, t):
    a, b, c, d = (np.asarray(point, dtype=float) for point in points)
    return tuple((1-t)**3*a + 3*(1-t)**2*t*b +
                 3*(1-t)*t*t*c + t**3*d)


def centreline():
    stem = [(10.0, -200.0 + 40.0 * i/12) for i in range(12)]
    right = stem + [_bezier(curve, i/60)
                    for curve in (LOWER_CURVE, SIDE_CURVE, CROWN_CURVE)
                    for i in range(60)]
    right.append(CROWN_CURVE[-1])
    right.extend((TOP_FLAT_HALF_WIDTH * (1 - i/7), 255.0)
                 for i in range(1, 8))
    return tuple(right + [(-x, y) for x, y in reversed(right[:-1])])


def _path_data():
    path = centreline()
    lengths = [0.0]
    for a, b in zip(path, path[1:]):
        lengths.append(lengths[-1] + hypot(b[0]-a[0], b[1]-a[1]))
    return path, lengths


def perimeter():
    return _path_data()[1][-1]


def segment_breaks():
    length = perimeter()
    return (0, FIRST_ARC, length / 2, length - FIRST_ARC, length)


def point_at(distance):
    path, lengths = _path_data()
    distance = min(max(distance, 0), lengths[-1])
    for i in range(len(lengths)-1):
        if lengths[i] <= distance <= lengths[i+1]:
            t = (distance-lengths[i])/(lengths[i+1]-lengths[i])
            a,b=path[i],path[i+1]
            return (a[0]+t*(b[0]-a[0]), a[1]+t*(b[1]-a[1]))
    return path[-1]


def path_between(start,end):
    path,lengths=_path_data()
    interior=[p for p,s in zip(path,lengths) if start+1e-6<s<end-1e-6]
    return [point_at(start)]+interior+[point_at(end)]


def _outline(path,width):
    vectors=[]; normals=[]
    for a,b in zip(path,path[1:]):
        v=np.asarray(b)-np.asarray(a);v=v/np.linalg.norm(v)
        vectors.append(v);normals.append(np.asarray((-v[1],v[0])))
    def side(sign):
        out=[np.asarray(path[0])+sign*normals[0]*width/2]
        for i in range(1,len(path)-1):
            a=np.asarray(path[i])+sign*normals[i-1]*width/2
            b=np.asarray(path[i])+sign*normals[i]*width/2
            cross=lambda u,v:u[0]*v[1]-u[1]*v[0]
            divisor=cross(vectors[i-1],vectors[i])
            if abs(divisor)<1e-9:out.append((a+b)/2)
            else:out.append(a+cross(b-a,vectors[i])/divisor*vectors[i-1])
        out.append(np.asarray(path[-1])+sign*normals[-1]*width/2)
        return out
    return [tuple(p) for p in side(-1)+list(reversed(side(1)))]


def _strip(path, width, height, z=0):
    faces=[]
    for level,span in ((0,width-2*BOTTOM_BEVEL),
                       (BOTTOM_BEVEL,width),
                       (height-TOP_BEVEL,width),
                       (height,width-2*TOP_BEVEL)):
        wire=Wire.make_polygon([(x,y,z+level) for x,y in _outline(path,span)])
        faces.append(Face(wire))
    return loft(faces,ruled=True)


def _lap(path,width,z,height):
    wire=Wire.make_polygon([(x,y,0) for x,y in _outline(path,width)])
    return Pos(0,0,z)*extrude(Face(wire),amount=height)


def segment(index):
    if not 0<=index<SEGMENTS:raise ValueError(index)
    breaks=segment_breaks()
    start,end=breaks[index:index+2]
    part=_strip(path_between(start,end),RIM_WIDTH,RIM_HEIGHT)
    # The two crown arcs meet on the symmetry plane. Trim their mitered
    # endpoints there before making the insertion joint.
    if index == 1:
        part &= Pos(0,-300,0)*Box(500,1000,RIM_HEIGHT,
                                  align=(Align.MIN,Align.MIN,Align.MIN))
    elif index == 2:
        part &= Pos(-500,-300,0)*Box(500,1000,RIM_HEIGHT,
                                    align=(Align.MIN,Align.MIN,Align.MIN))
    if index<SEGMENTS-1:
        part += _lap(path_between(end,end+LAP_LENGTH),LAP_WIDTH,
                     0,LAP_HEIGHT)
    if index>0:
        part -= _lap(path_between(start,start+LAP_LENGTH+0.2),
                     LAP_WIDTH+2*LAP_FIT,-0.1,LAP_HEIGHT+0.2)
    if index in (0,SEGMENTS-1):
        side=1 if index==0 else -1
        stem=(Pos(side*10,-180,0)*Box(14,40,RIM_HEIGHT,
             align=(Align.CENTER,Align.CENTER,Align.MIN)))
        part += stem
        part -= Pos(side*10,-192,-0.1)*Cylinder(
            M3_INSERT_PILOT_RADIUS,M3_INSERT_PILOT_DEPTH+0.1,
            align=(Align.CENTER,Align.CENTER,Align.MIN))
    return part
