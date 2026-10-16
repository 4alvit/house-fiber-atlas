#!/usr/bin/env python3
"""Three independent duct networks; no field terminal locations are selected."""
import json
from pathlib import Path
import matplotlib
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Circle

from ventilation_inputs import run


def build(ROOT, C):
    matplotlib.use("Agg")




    OUT = ROOT / "thermal-figures"
    OUT.mkdir(exist_ok=True)
    D = json.loads((ROOT / "data/ventilation-heat-recovery.json").read_text())
    DUCT = D["calculations"]["duct_example"]
    INK, MUTED = "#203d43", "#647a80"
    FRESH, EXTRACT, PROCESS = "#078780", "#b76235", "#496fba"
    PALE, LINE = "#f1f6f4", "#c4d2cf"
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 12,
                         "svg.fonttype": "none", "text.color": INK,
                         "savefig.facecolor": "white"})


    def box(ax, x, y, w, h, text="", color=LINE, fill="white", size=12, weight="normal"):
        ax.add_patch(FancyBboxPatch((x, y), w, h,
                                  boxstyle="round,pad=0.025,rounding_size=.1",
                                  facecolor=fill, edgecolor=color, linewidth=1.35))
        if text:
            ax.text(x + w / 2, y + h / 2, text, ha="center", va="center",
                    fontsize=size, weight=weight, linespacing=1.4)


    def path(ax, xy, color, width=2.4, **kwargs):
        ax.plot(*zip(*xy), color=color, lw=width, **kwargs)


    def arrow(ax, start, end, color, width=2.5):
        ax.annotate("", xy=end, xytext=start,
                    arrowprops={"arrowstyle": "-|>", "color": color, "lw": width,
                                "mutation_scale": 16, "shrinkA": 0, "shrinkB": 0})


    fig, ax = plt.subplots(figsize=(20.5, 17.2))
    ax.set(xlim=(0, 25.5), ylim=(0, 21))
    ax.axis("off")
    ax.text(.7, 20.40, "Three air systems · three separate duct networks", fontsize=25, weight="bold")
    ax.text(.7, 19.82, "System 2 is an unselected comparison: the owner prefers small water pipes. Attic and room ventilation remain in scope.",
            fontsize=12.1, color=MUTED)

    # 1: Outdoor ventilation of the attic itself.
    box(ax, .7, 15.05, 24.05, 4.1, color=LINE, fill=PALE)
    ax.text(1.08, 18.58, "1  ·  ATTIC VENTILATION", fontsize=16, weight="bold")
    ax.text(12.2, 18.60, "Roof openings shown symbolically; no terminal positions or airflow rate selected.",
            fontsize=10.8, color=MUTED)
    box(ax, 1.3, 16.55, 3.05, 1.05, "OUTDOORS", color=FRESH, size=12, weight="bold")
    box(ax, 8.8, 16.35, 6.2, 1.45, "ATTIC\nvented assembly to verify", color=MUTED, size=12.2)
    box(ax, 20.15, 16.55, 3.6, 1.05, "OUTDOORS", color=EXTRACT, size=12, weight="bold")
    arrow(ax, (4.35, 17.075), (8.8, 17.075), FRESH)
    arrow(ax, (15, 17.075), (20.15, 17.075), EXTRACT)
    for x in (6.55, 17.65):
        path(ax, [(x, 16.2), (x, 17.95)], MUTED, 1.4, ls="--")
    ax.text(6.55, 18.04, "Roof boundary", ha="center", fontsize=10, color=MUTED)
    ax.text(17.65, 18.04, "Roof boundary", ha="center", fontsize=10, color=MUTED)
    ax.text(6.55, 16.02, "LOW VENT", ha="center", fontsize=10.7, color=FRESH, weight="bold")
    ax.text(17.65, 16.02, "HIGH VENT", ha="center", fontsize=10.7, color=EXTRACT, weight="bold")
    ax.text(1.3, 15.40, "Passive path first. A powered exhaust fan is conditional on makeup-air and pressure review; no CFM is assigned.",
            fontsize=11.9, color=MUTED)

    # 2: The separate, closed-to-rooms HPWH process-air route.
    box(ax, .7, 8.10, 24.05, 6.55, color=LINE, fill="#f3f5fa")
    ax.text(1.08, 14.02, "2  ·  HPWH AIR RECOVERY — COMPARISON ONLY", fontsize=16, weight="bold")
    ax.text(1.08, 13.48, "Not selected: large air ducts through the second floor are impractical for this project.", fontsize=11.8, color=PROCESS)
    box(ax, 2.0, 11.98, 4.25, 1.02, "ATTIC PICKUP", color=PROCESS, size=12, weight="bold")
    box(ax, 11.15, 11.98, 4.75, 1.02, "SEPARATE ATTIC RETURN", color=PROCESS, size=11.6, weight="bold")
    ax.text(8.7, 12.49, "Prevent direct\nrecirculation", fontsize=10.6, ha="center", va="center", color=MUTED)
    path(ax, [(1.08, 11.42), (16.4, 11.42)], MUTED, 1.5, ls="--")
    ax.text(1.25, 11.10, "Ceiling / floor air and fire barriers: seal both duct penetrations", fontsize=10.6,
            color=MUTED, bbox={"facecolor": "#f3f5fa", "edgecolor": "none", "pad": 1})
    box(ax, 7.0, 9.28, 5.5, 1.38, f"RHEEM {D['appliance']['model']}\n{C['circuits']['placement_caption']}", color=PROCESS, size=11.6, weight="bold")
    path(ax, [(4.1, 11.98), (4.1, 9.97), (7.0, 9.97)], PROCESS)
    arrow(ax, (4.1, 10.5), (4.1, 9.97), PROCESS)
    arrow(ax, (5.6, 9.97), (7.0, 9.97), PROCESS)
    path(ax, [(12.5, 9.97), (14.6, 9.97), (14.6, 11.98)], PROCESS)
    arrow(ax, (14.6, 11.0), (14.6, 11.98), PROCESS)
    ax.text(2.05, 9.24, "Sealed, insulated\nintake duct", fontsize=10.5, color=PROCESS)
    ax.text(13.1, 9.24, "Sealed, insulated\noutlet duct", fontsize=10.5, color=PROCESS)
    ax.text(1.3, 8.55, "No open garage-air connection. Verify cabinet, adapter and duct leakage; maintain filter access.",
            fontsize=11.1, color=MUTED)
    path(ax, [(10.6, 9.28), (10.6, 8.96), (12.1, 8.96)], MUTED, 1.2)
    ax.text(12.23, 8.90, "Condensate to separate suitable drain", fontsize=9.6, color=MUTED)

    box(ax, 17.02, 11.82, 7.08, 1.40, color=PROCESS, fill="white")
    ax.text(17.35, 12.87, f"Duct example: two {DUCT['diameter_in']}-in ducts", fontsize=12, weight="bold", color=PROCESS)
    ax.text(17.35, 12.52, f"{DUCT['combined_physical_length_m']:.0f} m combined physical → {DUCT['equivalent_rigid_ft']:.2f} equivalent rigid ft\nConditional length-table check, not verified airflow.",
            fontsize=10.9, color=PROCESS, linespacing=1.45, va="top")
    box(ax, 17.02, 8.65, 7.08, 2.75, color="#b59247", fill="#fcf8ee")
    ax.text(17.35, 10.96, "TEMPERATURE AND FAILURE CONTROL", fontsize=11.1, weight="bold", color=EXTRACT)
    ax.text(17.35, 10.40, "60°C is a screening ceiling, not an approved setpoint.\nClarify OEM limits; allow operating margin.\nProve a complete approved paired alternate path open,\nor use an approved stop state on a fault.\nNever close the only path while the appliance runs.",
            fontsize=10.5, color=INK, va="top", linespacing=1.52)

    # 3: Two independent exchanger air channels and four supply/extract pairs.
    box(ax, .7, .75, 24.05, 6.95, color=LINE, fill=PALE)
    ax.text(1.08, 7.13, "3  ·  OUTDOOR-AIR VENTILATION FOR FOUR OCCUPIED ROOMS", fontsize=16, weight="bold")
    ax.text(1.08, 6.62, "Preferred concept: 4 supply + 4 extract terminals. Positions are symbolic; the purchased unit's technical model is unknown.",
            fontsize=11.3, color=MUTED)
    box(ax, 1.3, 5.1, 2.9, .86, "OUTDOOR OA", color=FRESH, size=11, weight="bold")
    box(ax, 1.3, 3.32, 2.9, .86, "OUTDOOR EA", color=EXTRACT, size=11, weight="bold")
    box(ax, 7.1, 2.90, 5.35, 3.22, color=MUTED, fill="white")
    ax.text(9.78, 5.73, "TWO-STREAM UNIT*", ha="center", fontsize=12.3, weight="bold")
    path(ax, [(7.35, 4.53), (12.2, 4.53)], MUTED, 1.5, ls="--")
    arrow(ax, (4.2, 5.30), (7.1, 5.30), FRESH)
    arrow(ax, (7.1, 5.30), (12.45, 5.30), FRESH)
    arrow(ax, (12.45, 3.75), (7.1, 3.75), EXTRACT)
    arrow(ax, (7.1, 3.75), (4.2, 3.75), EXTRACT)
    ax.text(9.77, 4.93, "FILTER + SUPPLY CORE CHANNEL", ha="center", fontsize=9.4, color=FRESH)
    ax.text(9.77, 3.25, "EXTRACT CORE CHANNEL", ha="center", fontsize=9.8, color=EXTRACT)
    ax.text(9.77, 4.12, "Heat exchange; no intentional air mixing", ha="center", fontsize=9.0, color=MUTED,
            bbox={"facecolor": "white", "edgecolor": "none", "pad": 1})
    ax.text(4.42, 5.58, "OA →", fontsize=11, color=FRESH, weight="bold")
    ax.text(4.42, 4.04, "← EA", fontsize=11, color=EXTRACT, weight="bold")
    ax.text(1.4, 2.98, "Separate outdoor terminals.\nLocation / separation per actual unit.\nNo attic or garage source air.", fontsize=10.2, color=MUTED, linespacing=1.45, va="top")

    path(ax, [(12.45, 5.30), (14.60, 5.30), (14.60, 2.85)], FRESH)
    path(ax, [(14.60, 5.30), (14.60, 5.75)], FRESH)
    arrow(ax, (12.7, 5.30), (14.3, 5.30), FRESH)
    ax.text(13.55, 5.71, "SA", fontsize=12, color=FRESH, weight="bold")
    rooms = [("Living room", 5.43), ("Studio", 4.51), ("Second bedroom", 3.59), ("Far bedroom", 2.67)]
    for room, y in rooms:
        box(ax, 16.05, y, 5.55, .62, room, color=LINE, size=11.8)
        arrow(ax, (14.60, y + .31), (16.05, y + .31), FRESH)
        arrow(ax, (21.60, y + .31), (23.1, y + .31), EXTRACT)
    path(ax, [(23.1, 5.74), (23.1, 2.05), (13.50, 2.05), (13.50, 3.75), (12.45, 3.75)], EXTRACT)
    arrow(ax, (19.6, 2.05), (17.8, 2.05), EXTRACT)
    arrow(ax, (13.5, 3.75), (12.45, 3.75), EXTRACT)
    ax.text(13.18, 3.99, "RA", fontsize=12, color=EXTRACT, weight="bold")
    ax.text(18.9, 1.66, "4 separate room-extract branches", fontsize=10.7, color=EXTRACT, ha="center")
    ax.text(7.12, 2.43, "*Confirm HRV/ERV type, port labels and fan curves.", fontsize=10.4, color=MUTED)
    ax.text(1.3, 1.14, "Balance both speeds with filters fitted and doors closed. Verify unit location, service access, condensate and frost controls from its manual.",
            fontsize=10.9, color=MUTED)
    ax.text(.8, .26, "OA: outdoor intake · SA: room supply · RA: room extract · EA: outdoor exhaust. Separate bathroom, range-hood and dryer ducts are not shown.",
            fontsize=10.6, color=MUTED)
    ax.text(.8, -.22, "Source: research/ventilation-heat-recovery.md + room-ventilation-design.md · Rheem AP22654 Rev01 · conditional schematic, not a route or installation approval.",
            fontsize=10, color=MUTED)

    for ext in ("svg", "png"):
        fig.savefig(OUT / f"28-independent-air-circuits.{ext}", dpi=180, bbox_inches="tight")
    plt.close(fig)
    print("Rendered thermal-figures/28-independent-air-circuits.svg and .png")

    # Normalize generated SVG whitespace without changing geometry.
    for svg_path in (ROOT / "thermal-figures").glob("28-*.svg"):
        svg_path.write_text("\n".join(line.rstrip() for line in svg_path.read_text().splitlines()) + "\n")


if __name__ == '__main__':
    run('circuits', build)
