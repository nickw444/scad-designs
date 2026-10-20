"""Regenerate frame and both installed net options."""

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
from views.telescopic_extended import render as telescopic_extended
from views.telescopic_print import render as telescopic_print
from views.telescopic_taper_detail import render as telescopic_taper_detail
from views.telescopic_taper_section import render as telescopic_taper_section
from views.telescopic_hex_net import render as telescopic_hex_net
from views.telescopic_socket_flat import render as telescopic_socket_flat
from views.telescopic_socket_underside import render as telescopic_socket_underside
from views.telescopic_receiver_detail import render as telescopic_receiver_detail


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
    telescopic_extended()
    telescopic_print()
    telescopic_taper_detail()
    telescopic_taper_section()
    telescopic_hex_net()
    telescopic_socket_flat()
    telescopic_socket_underside()
    telescopic_receiver_detail()
