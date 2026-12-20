# -*- coding: utf-8 -*-
# SPDX-License-Identifier: GPL-3.0-or-later
"""Write a sample mission: python tools/sample_mission.py NWE-06 out  ->  briefing PDF, .pln, INS page, SimBrief link."""
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from oilspill.engine import briefing, exports  # noqa: E402
from oilspill.engine.mission import plan_mission  # noqa: E402


def main(iid="NWE-06", out="out"):
    d = Path(out)
    d.mkdir(parents=True, exist_ok=True)
    m = plan_mission(iid, datetime(2026, 12, 20, 11, 5, tzinfo=timezone.utc))
    briefing.write_pdf(m, d / f"briefing_{iid}.pdf")
    (d / f"{iid}.pln").write_text(exports.pln(m), encoding="utf-8")
    (d / f"{iid}_INS.txt").write_text(exports.ins_page(m), encoding="utf-8")
    (d / f"{iid}_simbrief.txt").write_text(exports.simbrief_url(m) + "\n", encoding="utf-8")
    print(f"mission {m['id']} written to {d}")


if __name__ == "__main__":
    main(*sys.argv[1:3])
