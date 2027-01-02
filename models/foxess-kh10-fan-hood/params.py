"""Dimensions in mm. X runs left to right seen from the front, 0 midway
between the two fans. ``d`` is distance forward from the fans' wall-side edge
(CAD Y = -d). Z = 0 is the top of the fans.
"""
# --- Existing parts: 120 x 25 fans on seewesty's KH10 clip-on mounts (measured) ---
FAN, FAN_T, FAN_HOLE, FAN_BORE, FAN_HUB = 120.0, 25.0, 105.0, 116.0, 42.0
FAN_X = 60.05                   # fan centre from the middle; mounts sit edge to edge
MOUNT_T, MOUNT_CLIP, MOUNT_SEAT = 4.0, 16.0, 6.0    # plate, clip length, fin top below plate

# --- KH10 heatsink ---
FIN_PITCH, FIN_COUNT, FIN_T = 11.97, 21, 2.7
HEATSINK_H = 435.0

# --- Hood: one piece, printed standing on its back wall ---
WALL, FIT = 2.6, 0.3
# Fans slide in from the front, either way up. Tabs under them are clamped between
# fan and mount by the ordinary fan screws that hold the fan to the mount.
TAB_T, TAB = 2.0, 15.0
TAB_TOP = -(FAN_T + FIT)
SKIRT = FAN_T + FIT + TAB_T     # back and end walls reach down to the mount plate
SCREW_R = 2.75                  # clearance for 5 mm self-tapping fan screws
BACK, SILL_D = -(FIT + WALL), 123.2
# Front cover: fitted after the fans, its tongue lifting into a groove in the sill. Its tabs take the
# front fan screws; the hood's own front tabs stop short of them.
COVER_D, COVER_TOP, COVER_FIT = (FAN + FIT, FAN + FIT + WALL), 0.0, 0.3
HOOD_TAB_D = FAN - TAB - 0.7
TONGUE_H, SILL_FRONT = 2.5, 127.6
# Roof ridge: a V that turns water out to both ends, clear of the louvres
RIDGE_H, RIDGE_T, RIDGE_D = 5.0, 2.4, (84.0, 118.0)    # height, width, d at centre and ends
END = FAN_X + FAN / 2 + FIT     # inside face of each end wall
HEIGHT = 60.0                   # above the fans
LOUVRE_D = (121.0, 147.0)
LOUVRE_Z = (30.0,)              # inner (upper) edge of each blade; the roof lip acts as the last
LOUVRE_DROP, LOUVRE_T, LOUVRE_PITCH = 18.2, 1.8, 25.0
LIP = (149.0, 36.0)             # roof front edge
SILL_H = 8.0
RIB_T, RIB_X = 2.0, tuple(range(-90, 91, 30))
CABLE_NOTCH = (26.0, 72.0, 12.0)  # d range at the bottom, height, in each end wall
TIE_HOLE = (100.0, 12.0, 2.5)   # d, z, radius: safety tie in each end wall
BED = 250.0


def roof_outer():
    a, b, c = (70, HEIGHT - 3), (120, HEIGHT - 5), LIP
    curve = [tuple((1 - t) ** 2 * p + 2 * t * (1 - t) * q + t * t * r for p, q, r in zip(a, b, c))
             for t in [i / 12 for i in range(13)]]
    return [(BACK, HEIGHT)] + curve


def roof_z(d):
    """Height of the roof's outer face at d."""
    pts = roof_outer()
    for (a, y), (b, z) in zip(pts, pts[1:]):
        if a <= d <= b:
            return y + (z - y) * (d - a) / (b - a)
    raise ValueError(d)


def inset(points, t):
    """Offset an outer roof line inwards by t."""
    out = []
    for i, (d, z) in enumerate(points):
        (d0, z0), (d1, z1) = points[max(i - 1, 0)], points[min(i + 1, len(points) - 1)]
        n = ((d1 - d0) ** 2 + (z1 - z0) ** 2) ** .5
        out.append((d + t * (z1 - z0) / n, z - t * (d1 - d0) / n))
    out[0] = (points[0][0], out[0][1])
    return out
