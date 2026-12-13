"""M3 hardware on hand, matching the measured inventory recorded in
``models/sonos-era-100-ceiling-mount/parts/housing.py``.

M3 cap-head bolts (10 and 20 mm on hand) and brass heat-set inserts measured
at Ø4.4 mm with a Ø3.9 mm lead-in, set into a Ø4.0 mm printed pilot. By default the plate joints and the dial
self-tap straight into a printed pilot instead; drill a pilot out to Ø4.0 to
fit an insert later if a thread ever strips.
"""
M3_THREAD_RADIUS = 1.45            # measured Ø2.9 thread
M3_HEAD_RADIUS = 2.75              # Ø5.5 cap head
M3_HEAD_HEIGHT = 3.0
M3_SOCKET_AF = 2.5                 # hex key
M3_CLEARANCE_RADIUS = 1.65         # Ø3.3 through-hole
M3_COUNTERBORE_RADIUS = 2.9        # Ø5.8 head clearance
M3_INSERT_BODY_RADIUS = 2.2        # measured Ø4.4 insert
M3_INSERT_TIP_RADIUS = 1.95        # measured Ø3.9 lead-in
M3_INSERT_PILOT_RADIUS = 2.0       # Ø4.0 heat-set pilot
M3_INSERT_LENGTH = 5.7             # short M3 heat-set insert
M3_BOLT_LENGTHS = (10.0, 20.0)     # under-head lengths on hand
M3_TAP_PILOT_RADIUS = 1.35         # Ø2.7 modelled; prints ~Ø2.5: an M3 cuts its own thread in PETG
