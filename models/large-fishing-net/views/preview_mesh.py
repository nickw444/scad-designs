"""Lightweight mesh adapter for the installed hex-net assembly render."""

from math import cos, pi, sin

import numpy as np
import trimesh
from build123d import Vector


class PreviewMesh:
    def __init__(self, mesh):
        self.mesh = mesh

    def tessellate(self, *_args):
        return [Vector(*xyz) for xyz in self.mesh.vertices], self.mesh.faces.tolist()


def tube(path, radius=1.0, sides=6):
    closed = np.linalg.norm(path[0] - path[-1]) < 1e-4
    if closed:
        path = path[:-1]
    vertices, faces = [], []
    count = len(path)
    for index in range(count):
        tangent = (path[(index + 1) % count] - path[(index - 1) % count]
                   if closed else path[min(index + 1, count - 1)]
                   - path[max(index - 1, 0)])
        tangent /= np.linalg.norm(tangent)
        side = np.cross(tangent, (0., 0., 1.))
        if np.linalg.norm(side) < 1e-5:
            side = np.cross(tangent, (1., 0., 0.))
        side /= np.linalg.norm(side)
        other = np.cross(tangent, side)
        for spoke in range(sides):
            phase = 2 * pi * spoke / sides
            vertices.append(path[index] + radius *
                            (cos(phase) * side + sin(phase) * other))
    for index in range(count if closed else count - 1):
        nxt = (index + 1) % count
        for spoke in range(sides):
            successor = (spoke + 1) % sides
            a, b, c, d = (index * sides + spoke, nxt * sides + spoke,
                          nxt * sides + successor, index * sides + successor)
            faces.extend(((a, b, c), (a, c, d)))
    if not closed:
        for spoke in range(1, sides - 1):
            faces.append((0, spoke + 1, spoke))
            faces.append(((count - 1) * sides,
                          (count - 1) * sides + spoke,
                          (count - 1) * sides + spoke + 1))
    mesh = trimesh.Trimesh(vertices=vertices, faces=faces, process=False)
    if mesh.volume < 0:
        mesh.invert()
    return mesh
