import sys
from mika_gfx_seal import render_terminal_truecolor_graphic, open_gui_seal_window

if __name__ == "__main__":
    if "--window" in sys.argv:
        open_gui_seal_window()
    else:
        render_terminal_truecolor_graphic(46)
