"""Regenerate frame, fixed handle, and hex-net views."""

from views.assembled_front import render as front
from views.assembled_angle import render as angle
from views.exploded import render as exploded
from views.assembled_hex_net import render as hex_net
from views.hex_parts import render as hex_parts
from views.hex_bottom_detail import render as hex_bottom_detail
from views.hex_pair_layout import render as hex_pair_layout
from views.handle_print_layout import render as handle_print_layout
from views.handle_joint_detail import render as handle_joint_detail
from views.socket_entry_detail import render as socket_entry_detail
from views.handle_fastener_detail import render as handle_fastener_detail
from views.frame_lap_detail import render as frame_lap_detail
from views.frame_profile import render as frame_profile
from views.frame_print_layout import render as frame_print_layout


if __name__ == "__main__":
    front()
    angle()
    exploded()
    hex_net()
    hex_parts()
    hex_bottom_detail()
    hex_pair_layout()
    handle_print_layout()
    handle_joint_detail()
    socket_entry_detail()
    handle_fastener_detail()
    frame_lap_detail()
    frame_profile()
    frame_print_layout()
