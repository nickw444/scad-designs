"""M3 hardware on hand, matching the measured inventory recorded in
``models/sonos-era-100-ceiling-mount/parts/housing.py``.

M3 cap-head bolts (10 and 20 mm on hand) and brass heat-set inserts measured
at Ø4.4 mm with a Ø3.9 mm lead-in, set into a Ø4.0 mm printed pilot. Every
fixing on the gripper is an M3 × 10 mm cap head into an insert.
"""
M3_THREAD_RADIUS = 1.45            # measured Ø2.9 thread
M3_HEAD_RADIUS = 2.75              # Ø5.5 cap head
M3_HEAD_HEIGHT = 3.0
M3_CLEARANCE_RADIUS = 1.65         # Ø3.3 through-hole
M3_COUNTERBORE_RADIUS = 2.9        # Ø5.8 head clearance
M3_BOLT_LENGTH = 10.0              # under-head length
M3_INSERT_BODY_RADIUS = 2.2        # measured Ø4.4 insert
M3_INSERT_TIP_RADIUS = 1.95        # measured Ø3.9 lead-in
M3_INSERT_PILOT_RADIUS = 2.0       # Ø4.0 heat-set pilot
M3_INSERT_LENGTH = 5.7             # typical short M3 heat-set insert
M3_INSERT_PILOT_DEPTH = 9.0        # Sonos pilot depth; clears a 10 mm bolt
