"""
Visualization module for Supply Chain Network Optimization.
Generates 4 clean, publication-grade charts saved to outputs/charts/.
"""

import os
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from data.supply_chain_data import PLANTS, WAREHOUSES, CUSTOMERS

plt.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": ["DejaVu Sans", "Arial"],
    "axes.edgecolor": "#CCCCCC",
    "axes.linewidth": 0.8,
    "figure.facecolor": "white",
    "axes.facecolor": "white",
})


def plot_network_flows(baseline_res, out_path):
    """Generates a clean 3-tier supply chain flow diagram for the Baseline Optimal network."""
    fig, ax = plt.subplots(figsize=(11, 6.2), dpi=220)
    ax.axis("off")

    plant_pos = {p: (0.12, 0.78 - i * 0.28) for i, p in enumerate(PLANTS)}
    wh_pos = {w: (0.50, 0.84 - i * 0.23) for i, w in enumerate(WAREHOUSES)}
    cust_pos = {c: (0.88, 0.88 - i * 0.155) for i, c in enumerate(CUSTOMERS)}

    open_wh = set(baseline_res["open_warehouses"])

    # Draw inbound edges
    for _, row in baseline_res["inbound_flows"].iterrows():
        x1, y1 = plant_pos[row["Plant"]]
        x2, y2 = wh_pos[row["Warehouse"]]
        lw = max(1.0, row["Units"] / 2600.0)
        ax.annotate(
            "", xy=(x2 - 0.075, y2), xytext=(x1 + 0.075, y1),
            arrowprops=dict(arrowstyle="-|>", color="#3B6E8C", lw=lw, alpha=0.72, mutation_scale=13)
        )
        t = 0.34 if row["Plant"] == "Plant_Pune" else 0.56
        mx, my = x1 + t * (x2 - x1), y1 + t * (y2 - y1) + 0.014
        ax.text(mx, my, f"{int(row['Units']):,}", fontsize=8, color="#1F3A52",
                ha="center", va="center", bbox=dict(boxstyle="round,pad=0.18", fc="white", ec="none", alpha=0.85))

    # Draw outbound edges
    for _, row in baseline_res["outbound_flows"].iterrows():
        x1, y1 = wh_pos[row["Warehouse"]]
        x2, y2 = cust_pos[row["Customer"]]
        lw = max(1.0, row["Units"] / 2600.0)
        ax.annotate(
            "", xy=(x2 - 0.075, y2), xytext=(x1 + 0.075, y1),
            arrowprops=dict(arrowstyle="-|>", color="#2E8B57", lw=lw, alpha=0.72, mutation_scale=13)
        )
        t = 0.36 if row["Customer"] in ("Hub_Kolkata", "Hub_Indore") else 0.58
        mx, my = x1 + t * (x2 - x1), y1 + t * (y2 - y1) + 0.012
        ax.text(mx, my, f"{int(row['Units']):,}", fontsize=8, color="#1B4D3E",
                ha="center", va="center", bbox=dict(boxstyle="round,pad=0.18", fc="white", ec="none", alpha=0.85))

    def draw_node(x, y, label, fc, ec, text_color="white"):
        rect = mpatches.FancyBboxPatch(
            (x - 0.075, y - 0.036), 0.15, 0.072,
            boxstyle="round,pad=0.008,rounding_size=0.015",
            facecolor=fc, edgecolor=ec, linewidth=1.4, zorder=4
        )
        ax.add_patch(rect)
        ax.text(x, y, label.replace("_", " "), ha="center", va="center",
                fontsize=8.8, fontweight="bold", color=text_color, zorder=5)

    for p, (x, y) in plant_pos.items():
        draw_node(x, y, p, "#1F3A52", "#142636")
    for w, (x, y) in wh_pos.items():
        if w in open_wh:
            draw_node(x, y, w, "#2C7BB6", "#1D5680")
        else:
            draw_node(x, y, f"{w}\n(Closed)", "#E8ECEF", "#9AA5B1", text_color="#616E7C")
    for c, (x, y) in cust_pos.items():
        draw_node(x, y, c, "#2E8B57", "#1F603B")

    # Tier headers
    ax.text(0.12, 0.96, "TIER 1: PLANTS", ha="center", fontsize=10, fontweight="bold", color="#1F3A52")
    ax.text(0.50, 0.96, "TIER 2: WAREHOUSES", ha="center", fontsize=10, fontweight="bold", color="#2C7BB6")
    ax.text(0.88, 0.96, "TIER 3: RETAIL HUBS", ha="center", fontsize=10, fontweight="bold", color="#2E8B57")

    ax.set_xlim(0, 1)
    ax.set_ylim(0.02, 1.02)
    ax.set_title(
        "Optimal Supply Chain Network Flows (Baseline Scenario — Units/Month)",
        fontsize=12.5, fontweight="bold", color="#111111", pad=10
    )
    plt.tight_layout()
    plt.savefig(out_path, dpi=220, bbox_inches="tight")
    plt.close()


def plot_scenario_costs(results, out_path):
    """Generates a clean stacked bar chart of logistics cost components across scenarios."""
    labels = [r["scenario"].replace(" ", "\n", 1) for r in results]
    fixed = np.array([r["fixed_cost"] / 1e5 for r in results])
    inbound = np.array([r["inbound_cost"] / 1e5 for r in results])
    outbound = np.array([r["outbound_cost"] / 1e5 for r in results])

    x = np.arange(len(labels))
    width = 0.52

    fig, ax = plt.subplots(figsize=(9.5, 5.2), dpi=220)
    p1 = ax.bar(x, fixed, width, label="Fixed Facility Cost", color="#1F3A52")
    p2 = ax.bar(x, inbound, width, bottom=fixed, label="Inbound Freight Cost", color="#4A90B8")
    p3 = ax.bar(x, outbound, width, bottom=fixed + inbound, label="Outbound Freight Cost", color="#76B7B2")

    totals = fixed + inbound + outbound
    for i, total in enumerate(totals):
        ax.text(i, total + 0.55, f"₹{total:.2f}L", ha="center", va="bottom",
                fontsize=9.5, fontweight="bold", color="#222222")

    ax.set_ylabel("Monthly Logistics Cost (INR Lakhs)", fontsize=10.5, fontweight="bold", color="#222222")
    ax.set_title("Monthly Logistics Cost Breakdown Across Scenarios", fontsize=12.5, fontweight="bold", pad=12)
    ax.set_xticks(x)
    ax.set_xticklabels(labels, fontsize=9.2)
    ax.set_ylim(0, max(totals) * 1.18)
    ax.grid(axis="y", linestyle="--", alpha=0.45, color="#BDBDBD")
    ax.set_axisbelow(True)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.legend(frameon=False, loc="upper left", ncol=3, fontsize=9.2)

    plt.tight_layout()
    plt.savefig(out_path, dpi=220, bbox_inches="tight")
    plt.close()


def plot_warehouse_utilization(results, out_path):
    """Generates a grouped bar chart comparing warehouse capacity utilization (%) across scenarios."""
    wh_names = [w.replace("WH_", "") for w in WAREHOUSES]
    x = np.arange(len(wh_names))
    bar_w = 0.19
    colors = ["#1F3A52", "#4A90B8", "#E07A5F", "#3D9970"]

    fig, ax = plt.subplots(figsize=(9.5, 5.2), dpi=220)
    for idx, r in enumerate(results):
        vals = [r["warehouse_utilization"][w] for w in WAREHOUSES]
        offset = (idx - 1.5) * bar_w
        bars = ax.bar(x + offset, vals, bar_w, label=r["scenario"], color=colors[idx])
        for bar, v in zip(bars, vals):
            if v > 0:
                ax.text(bar.get_x() + bar.get_width() / 2, v + 1.5, f"{v:.0f}%",
                        ha="center", va="bottom", fontsize=7.6, color="#222222")

    ax.axhline(90, color="#C0392B", linestyle="--", linewidth=1.0, alpha=0.75, label="90% Congestion Threshold")
    ax.set_ylabel("Capacity Utilization (%)", fontsize=10.5, fontweight="bold", color="#222222")
    ax.set_title("Regional Warehouse Capacity Utilization by Scenario", fontsize=12.5, fontweight="bold", pad=12)
    ax.set_xticks(x)
    ax.set_xticklabels(wh_names, fontsize=10)
    ax.set_ylim(0, 114)
    ax.grid(axis="y", linestyle="--", alpha=0.45, color="#BDBDBD")
    ax.set_axisbelow(True)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.legend(frameon=False, loc="upper left", ncol=2, fontsize=8.5)

    plt.tight_layout()
    plt.savefig(out_path, dpi=220, bbox_inches="tight")
    plt.close()


def plot_cost_vs_leadtime(results, out_path):
    """Generates a clean Unit Cost vs. Average Delivery Lead Time comparison chart."""
    fig, ax = plt.subplots(figsize=(8.8, 5.0), dpi=220)
    colors = ["#1F3A52", "#4A90B8", "#E07A5F", "#3D9970"]
    markers = ["o", "s", "D", "^"]

    for i, r in enumerate(results):
        ax.scatter(
            r["avg_lead_time_hrs"], r["cost_per_unit"],
            s=170, color=colors[i], marker=markers[i], edgecolor="white", linewidth=1.4, zorder=4
        )
        dx = 0.14 if i != 2 else -0.16
        ha = "left" if i != 2 else "right"
        dy = {0: 0.4, 1: -1.5, 2: 0.6, 3: 0.6}.get(i, 0.5)
        ax.annotate(
            f"{r['scenario']}\n(₹{r['cost_per_unit']:.2f}/unit, {r['avg_lead_time_hrs']:.2f}h)",
            xy=(r["avg_lead_time_hrs"], r["cost_per_unit"]),
            xytext=(r["avg_lead_time_hrs"] + dx, r["cost_per_unit"] + dy),
            fontsize=8.6, color="#222222", ha=ha,
            bbox=dict(boxstyle="round,pad=0.25", fc="#F8F9FA", ec="#D5D8DC", lw=0.7)
        )

    ax.set_xlabel("Weighted Average Outbound Lead Time (Hours)", fontsize=10.5, fontweight="bold")
    ax.set_ylabel("Total Cost per Unit Delivered (INR)", fontsize=10.5, fontweight="bold")
    ax.set_title("Cost-Efficiency vs. Delivery Speed Trade-off Across Scenarios", fontsize=12.5, fontweight="bold", pad=12)
    ax.set_xlim(15.0, 19.6)
    ax.set_ylim(178, 210)
    ax.grid(True, linestyle="--", alpha=0.45, color="#BDBDBD")
    ax.set_axisbelow(True)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    plt.tight_layout()
    plt.savefig(out_path, dpi=220, bbox_inches="tight")
    plt.close()


def generate_all_charts(results, chart_dir="outputs/charts"):
    os.makedirs(chart_dir, exist_ok=True)
    plot_network_flows(results[0], os.path.join(chart_dir, "01_network_flow_diagram.png"))
    plot_scenario_costs(results, os.path.join(chart_dir, "02_scenario_cost_comparison.png"))
    plot_warehouse_utilization(results, os.path.join(chart_dir, "03_warehouse_utilization.png"))
    plot_cost_vs_leadtime(results, os.path.join(chart_dir, "04_cost_vs_leadtime_tradeoff.png"))
