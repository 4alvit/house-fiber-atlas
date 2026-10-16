"""Render conditional hydronic concept and calculated sensitivities."""

def build(inputs, write_figure):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import FancyBboxPatch, Circle, Polygon
    from analyze_attic_hydronics import collector

    DATA = inputs['model']
    REF = DATA["reference_day"]
    INK = "#203d43"
    MUTED = "#61777d"
    BLUE = "#3a74a6"
    HOT = "#bc672f"
    TEAL = "#078780"
    PALE = "#eef4f2"
    GOLD = "#b48c35"
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 12,
                         "svg.fonttype": "none", "axes.spines.top": False,
                         "axes.spines.right": False, "text.color": INK,
                         "axes.labelcolor": INK, "axes.titlecolor": INK,
                         "savefig.facecolor": "white"})


    def save(fig, stem):
        for ext in ("svg", "png"):
            write_figure(fig, f"thermal-figures/{stem}.{ext}", dpi=180, bbox_inches="tight")
        plt.close(fig)


    def box(ax, x, y, w, h, label="", fc=PALE, ec=MUTED, fs=12, weight="normal"):
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.12",
                                  facecolor=fc, edgecolor=ec, linewidth=1.3))
        if label:
            ax.text(x + w / 2, y + h / 2, label, ha="center", va="center",
                    fontsize=fs, weight=weight, linespacing=1.45)


    def line(ax, points, color, lw=2.4, **kwargs):
        ax.plot(*zip(*points), color=color, lw=lw, **kwargs)


    def arrow(ax, start, end, color, lw=2.2):
        ax.annotate("", xy=end, xytext=start,
                    arrowprops={"arrowstyle": "-|>", "color": color, "lw": lw,
                                "mutation_scale": 15, "shrinkA": 0, "shrinkB": 0})


    fig, ax = plt.subplots(figsize=(18.4, 13.8))
    ax.set(xlim=(0, 22.3), ylim=(0, 16))
    ax.axis("off")
    ax.text(.65, 15.55, "Attic heat to domestic water: storage topology",
            fontsize=22, weight="bold")
    ax.text(.65, 14.97, "One closed collection circuit. Potable water stays separated. Schematic, not to scale or approved for construction.",
            fontsize=12, color=MUTED)

    box(ax, .8, 8.2, 8.25, 6.1, fc="#f4f6f3", ec="#c4d0ca")
    ax.text(1.15, 13.72, "ATTIC · exposed collector", weight="bold", fontsize=15)
    ax.text(1.15, 13.20, '3/4-in oxygen-barrier PEX · 100 m active total', fontsize=11.5)
    for row_y, name in [(11.45, "A"), (9.80, "B")]:
        box(ax, 2.55, row_y - .35, 4.5, .9, f"Loop {name} · 50 m · about 1 L/min", fc="white", ec=HOT, fs=11.5)
        arrow(ax, (1.7, row_y + .1), (2.55, row_y + .1), BLUE)
        arrow(ax, (7.05, row_y + .1), (8.4, row_y + .1), HOT)
        ax.add_patch(Polygon([(2.14, row_y - .04), (2.4, row_y + .23),
                              (2.4, row_y - .04), (2.14, row_y + .23)],
                             color=BLUE))
    line(ax, [(1.7, 7.45), (1.7, 11.55)], BLUE)
    line(ax, [(8.4, 9.9), (8.4, 12.6), (13.35, 12.6)], HOT)
    arrow(ax, (10.6, 12.6), (12.0, 12.6), HOT)
    ax.text(4.9, 8.75, "Balance branches; support for expansion.\nKeep tubing exposed to attic heat.",
            fontsize=11, ha="center", color=MUTED, linespacing=1.5)

    box(ax, 13.35, 8.75, 4.8, 4.9, fc="#edf4f5", ec=BLUE)
    ax.text(15.75, 13.10, "DOWNSTAIRS BUFFER", fontsize=13, weight="bold", ha="center")
    ax.text(15.75, 12.48, "200 L reference, size open\nsame nonpotable fluid", fontsize=12.2,
            ha="center", va="center", linespacing=1.4)
    coil_points = [(14.2, 9.28), (14.2, 10.85), (17.3, 10.85), (17.3, 10.50),
                   (14.65, 10.50), (14.65, 10.15), (17.3, 10.15), (17.3, 9.8),
                   (15.05, 9.8), (15.05, 9.45), (17.3, 9.45), (17.3, 9.28)]
    line(ax, coil_points, TEAL, 2.6)
    ax.text(15.75, 11.35, "Immersed listed double-wall\npotable heat exchanger", ha="center",
            fontsize=10.8, color=TEAL, linespacing=1.3)
    line(ax, [(14.0, 8.75), (14.0, 7.45), (1.7, 7.45)], BLUE)
    arrow(ax, (12.0, 7.45), (10.0, 7.45), BLUE)
    arrow(ax, (5.0, 7.45), (3.6, 7.45), BLUE)
    ax.add_patch(Circle((8.5, 7.45), .31, facecolor="white", edgecolor=BLUE, lw=2))
    ax.add_patch(Polygon([(8.65, 7.26), (8.65, 7.64), (8.27, 7.45)], color=BLUE))
    ax.text(8.5, 6.92, "ONE PUMP", ha="center", fontsize=10.8, weight="bold")
    ax.text(4.8, 7.96, "Insulated common supply + return · 20 m reference", ha="center", fontsize=10.2, color=BLUE)
    ax.text(4.9, 6.74, "Check valve + flow proof", ha="center", fontsize=10.5)
    ax.add_patch(Polygon([(5.8, 7.27), (5.8, 7.63), (5.42, 7.45)], color=BLUE))
    line(ax, [(5.38, 7.24), (5.38, 7.66)], BLUE, 1.5)
    line(ax, [(11.0, 7.45), (11.0, 6.80)], BLUE, 1.6)
    ax.add_patch(Circle((11.0, 6.65), .20, fc="white", ec=BLUE, lw=1.6))
    ax.text(11.5, 6.62, "Expansion vessel\nsize / precharge TBD", fontsize=10.1, va="center", linespacing=1.3)

    ax.scatter([9.55], [12.6], color=HOT, s=60, zorder=5)
    ax.text(9.45, 12.13, "T collector", color=HOT, fontsize=10.3)
    ax.scatter([18.15], [9.20], color=BLUE, s=60, zorder=5)
    ax.text(18.46, 8.88, "T buffer", color=BLUE, fontsize=10.3)
    box(ax, 18.95, 11.00, 2.65, 2.60,
        "DIFFERENTIAL\nCONTROL\n+ PV permission\n+ flow / leak limits", fs=10.9, fc="#fcf7e9", ec=GOLD)
    line(ax, [(9.55, 12.6), (9.55, 14.10), (20.3, 14.10), (20.3, 13.6)], GOLD, 1.25, ls="--")
    line(ax, [(18.15, 9.2), (20.3, 9.2), (20.3, 11.0)], GOLD, 1.25, ls="--")
    ax.text(18.95, 10.50, "Compare collector and buffer", fontsize=9.4, color=GOLD,
            bbox={"facecolor": "white", "edgecolor": "none", "pad": 1.5})
    box(ax, 17.45, 6.4, 4.15, 1.65, "Relief, fill and air/purge\nprovisions need final sizing.\nNever isolate heated fluid\nfrom required protection.", fs=10.1, fc="white")
    line(ax, [(18.15, 8.8), (19.3, 8.8), (19.3, 8.05)], MUTED, 1.1, ls=":")

    box(ax, .8, .65, 20.8, 5.15, fc="#f8faf9", ec="#c4d0ca")
    ax.text(1.15, 5.30, "POTABLE FUNCTIONAL PATH · the same immersed exchanger is shown again below", fontsize=12, weight="bold")
    box(ax, 1.20, 2.95, 2.45, 1.10, "Cold mains", fc="white", ec=TEAL)
    box(ax, 6.1, 2.95, 4.65, 1.10, "Same immersed exchanger\nUA 600 W/K assumed", fc="white", ec=TEAL, fs=11.5)
    box(ax, 13.10, 2.70, 4.50, 1.60, "Original Rheem cold inlet\n+ intact HydroBoost\nXE50T10HM00U0", fc="white", ec=HOT, fs=11)
    box(ax, 19.2, 2.95, 1.85, 1.10, "Fixtures", fc="white", ec=TEAL, fs=11.5)
    arrow(ax, (3.65, 3.5), (6.10, 3.5), TEAL)
    arrow(ax, (10.75, 3.5), (13.10, 3.5), TEAL)
    arrow(ax, (17.6, 3.5), (19.2, 3.5), TEAL)
    line(ax, [(4.65, 3.5), (4.65, 2.13), (11.90, 2.13), (11.90, 3.5)], TEAL, 1.8, ls="--")
    arrow(ax, (7.6, 2.13), (9.0, 2.13), TEAL, 1.6)
    ax.text(8.25, 1.58, "Service bypass · final valve / backflow / expansion design required", fontsize=10.2, ha="center", color=TEAL)
    ax.text(15.35, 4.77, "MANUFACTURER ACCEPTANCE GATE", fontsize=10.1, weight="bold", ha="center", color=HOT)
    ax.text(17.3, 1.80, "Preheat also warms the mixer cold supply.\nNo allowed maximum inlet is established.\nT&P stays separate and unobstructed.", fontsize=10.1,
            ha="center", va="center", color=HOT, linespacing=1.4)
    ax.text(1.15, 1.0, inputs['context']['winter_caption'],
            fontsize=10.5, color=MUTED)
    ax.text(.8, .13, "Source: attic-hydronic-analysis.json and review · Rheem AP22654 Rev01 · no selected coil or pump · not a plumbing approval.", fontsize=10, color=MUTED)
    save(fig, "25-hydronic-concept")


    fig, axs = plt.subplots(2, 2, figsize=(16.5, 12.2), layout="constrained")
    fig.suptitle("Bare PEX collection: heat captured is not electricity saved", fontsize=22, weight="bold", color=INK)
    ax = axs[0, 0]
    temperatures = list(range(20, 46))
    for flow, color in [(1, MUTED), (2, TEAL), (4, HOT)]:
        watts = [collector("3/4", 100, 6, flow, 45, t)["heat_w"] for t in temperatures]
        ax.plot(temperatures, watts, color=color, lw=2.4, label=f"{flow} L/min total")
    ax.set(title="A  ·  Finite temperature difference limits output",
           xlabel="Collector inlet temperature, °C", ylabel="Heat collected, W", xlim=(20, 45), ylim=(0, 1000))
    ax.text(.03, .97, "100 m of 3/4-in PEX; environment 45°C\nEffective external coefficient 6 W/(m²·K)",
            transform=ax.transAxes, va="top", fontsize=10.5, bbox={"facecolor": "white", "edgecolor": "none", "alpha": .9})
    ax.legend(loc="upper right", fontsize=10.5)
    ax.grid(alpha=.18)
    q_cold = DATA["reference_thermal_cold"]["heat_w"]
    q_warm = DATA["reference_thermal_warm"]["heat_w"]
    ax.scatter([20, 35], [q_cold, q_warm], color=TEAL, zorder=5)
    ax.annotate(f"{q_cold:.0f} W", (20, q_cold), (21.1, 770), fontsize=11, color=TEAL)
    ax.annotate(f"{q_warm:.0f} W", (35, q_warm), (35.8, 355), fontsize=11, color=TEAL)

    ax = axs[0, 1]
    trace = DATA["reference_day_trace"]
    ax.axvspan(0, 6, color="#fbebdb", alpha=.7)
    ax.axvspan(6, 8, color="#edf0f1", alpha=.7)
    ax.axvspan(8, 8.3125, color="#dbefec", alpha=.9)
    ax.plot([0] + [x["elapsed_h"] for x in trace], [20] + [x["buffer_c"] for x in trace], color=INK, lw=2.6, label="Buffer")
    draw = [x for x in trace if x["stage"] == "draw"]
    ax.plot([x["elapsed_h"] for x in draw], [x["potable_outlet_c"] for x in draw], color=TEAL, lw=2.5, marker="o", markersize=4, label="Preheated draw")
    ax.set(title="B  ·  Reference storage and one later draw",
           xlabel="Elapsed time, h", ylabel="Water temperature, °C", xlim=(0, 8.6), ylim=(19, 37))
    ax.text(2.7, 35.7, "6 h collection", ha="center", color=HOT, fontsize=10.5)
    ax.text(7.0, 35.7, "2 h hold", ha="center", color=MUTED, fontsize=10.5)
    ax.annotate("150 L draw\nat 8 L/min", (8.15, 32.2), (6.1, 33.5), fontsize=10.2,
                arrowprops={"arrowstyle": "->", "color": MUTED})
    ax.text(.03, .06, "200 L buffer + 27.4 L loop warm-up\n20°C cold supply / room; coil UA 600 W/K",
            transform=ax.transAxes, fontsize=10.5, color=MUTED,
            bbox={"facecolor": "white", "edgecolor": "none", "alpha": .88})
    ax.legend(loc="center left", fontsize=10.5)
    ax.grid(alpha=.18)

    ax = axs[1, 0]
    components = [
        ("Delivered to 150 L draw", REF["useful_potable_heat_kwh"], TEAL),
        ("Still in buffer after draw", REF["buffer_heat_remaining_kwh"], BLUE),
        ("Left in isolated collector loop", REF["loop_heat_stranded_at_stop_kwh"], GOLD),
        ("All modeled thermal losses", REF["active_heat_loss_kwh"] + REF["hold_heat_loss_kwh"] + REF["draw_heat_loss_kwh"], MUTED),
    ]
    left = 0
    for name, value, color in components:
        ax.barh([0], [value], left=left, color=color, edgecolor="white", height=.38, label=f"{name}: {value:.3f} kWh")
        if value > .38:
            ax.text(left + value / 2, 0, f"{value:.3f}", ha="center", va="center", color="white", fontsize=11, weight="bold")
        left += value
    ax.set(title="C  ·  Where the 3.517 kWh of collected heat goes",
           xlabel="Thermal energy, kWh", yticks=[], xlim=(0, 3.7), ylim=(-.55, .45))
    ax.legend(loc="lower left", bbox_to_anchor=(0, -.02), fontsize=10.5, frameon=False)
    ax.text(.02, .89, "One six-hour charge, two-hour hold, one draw.\nRemaining heat is not credited as already delivered.",
            transform=ax.transAxes, fontsize=10.8, color=MUTED)
    ax.grid(axis="x", alpha=.15)

    ax = axs[1, 1]
    cops = [2 + x / 20 for x in range(41)]
    for pump, color in [(10, BLUE), (20, TEAL), (40, HOT)]:
        values = [REF["useful_potable_heat_kwh"] / cop - pump * 6 / 1000 - .048 for cop in cops]
        ax.plot(cops, values, lw=2.4, color=color, label=f"{pump} W pump × 6 h")
    ax.axhline(0, color=MUTED, lw=1.2, ls="--")
    ax.scatter([3], [REF["net_electric_saving_kwh_at_cop3"]], s=70, color=TEAL, zorder=5)
    ax.annotate("Reference: +0.209 kWh", (3, REF["net_electric_saving_kwh_at_cop3"]),
                (2.12, .095), fontsize=11, color=TEAL, arrowprops={"arrowstyle": "->", "color": TEAL})
    ax.set(title="D  ·  Net electricity saving for that draw only",
           xlabel="Marginal HPWH COP (assumed; not product UEF)", ylabel="Net electricity saved, kWh",
           xlim=(2, 4), ylim=(-.04, .5))
    ax.text(.03, .96, "1.132 kWh useful heat / COP − auxiliaries\nEvery curve includes 2 W control × 24 h",
            transform=ax.transAxes, va="top", fontsize=10.5)
    ax.legend(loc="upper right", bbox_to_anchor=(1, .76), fontsize=10.5)
    ax.grid(alpha=.18)

    fig.supxlabel("Screening assumptions, not measured yield: fixed 45°C environment, water-only loop, hypothetical coil and pump.\n"
                  "Attic cooling, weather, glycol, actual draw profile and Rheem preheated-inlet compatibility remain unresolved.\n"
                  "Source: data/attic-hydronic-analysis.json · scripts/analyze_attic_hydronics.py · 2026-10-15", fontsize=10.5, color=MUTED)
    save(fig, "26-hydronic-performance")



if __name__ == "__main__":
    from thermal_figure_inputs import run
    run('attic_hydronic_figures', build)
