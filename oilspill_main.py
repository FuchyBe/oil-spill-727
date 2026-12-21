# -*- coding: utf-8 -*-
# SPDX-License-Identifier: GPL-3.0-or-later
"""oil-spill-727 entry point.

  OilSpill727.exe            -> window (Qt WebEngine) and the local server
  OilSpill727.exe --server   -> local server only (tests, or use a browser on http://127.0.0.1:47840/)
"""
import sys

if __name__ == "__main__":
    if "--server" in sys.argv:
        from oilspill.server import run
        sys.exit(run())
    from oilspill.app import main
    sys.exit(main())
