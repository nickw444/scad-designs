"""M3 hardware on hand, matching the measured inventory used by
``models/sonos-era-100-ceiling-mount/parts/housing.py``.

M3 cap-head bolts (10 and 20 mm on hand) and Ø4.4 mm (measured) brass
heat-set inserts. The bolt length used is ``VentParams.bolt_length``.
"""
M3_THREAD_RADIUS = 1.45            # measured Ø2.9 thread
M3_HEAD_RADIUS = 2.75              # Ø5.5 cap head
M3_HEAD_HEIGHT = 3.0
M3_CLEARANCE_RADIUS = 1.65         # Ø3.3 through-hole
M3_COUNTERBORE_RADIUS = 2.9        # Ø5.8 head clearance
M3_COUNTERBORE_DEPTH = 4.0         # Sonos joint recess: Ø5.8 x 4.0, head 1 mm below the face
M3_UNDER_HEAD_MIN = 2.0            # material kept under the head (Sonos joints)
M3_INSERT_BODY_RADIUS = 2.2        # measured Ø4.4 insert
M3_INSERT_PILOT_RADIUS = 2.0       # Ø4.0 heat-set pilot
M3_INSERT_LENGTH = 5.7             # typical short M3 heat-set insert
