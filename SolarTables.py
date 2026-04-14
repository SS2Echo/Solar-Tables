"""
Solar Cell Performance Table Generator
Efficiency Improvement of Silicon Solar Cells under Indian Climatic Conditions
Shaurya Sanku — IIIT Bhubaneswar
"""

def print_header():
    print("\n" + "=" * 65)
    print("   SILICON SOLAR CELL PERFORMANCE ANALYSER")
    print("   IIIT Bhubaneswar — Indian Climatic Conditions Study")
    print("=" * 65)

def print_divider():
    print("-" * 65)

def print_table(headers, rows, col_widths=None):
    if col_widths is None:
        col_widths = [max(len(str(row[i])) for row in rows + [headers]) + 2
                      for i in range(len(headers))]
    header_row = " | ".join(str(h).ljust(col_widths[i]) for i, h in enumerate(headers))
    print(print_divider.__doc__ or "")
    print("-" * len(header_row))
    print(header_row)
    print("-" * len(header_row))
    for row in rows:
        print(" | ".join(str(v).ljust(col_widths[i]) for i, v in enumerate(row)))
    print("-" * len(header_row))


# ─── TABLE 1: Temperature Effect ─────────────────────────────────────────────

def calc_temperature_row(ambient_temp):
    """
    Calculate solar cell output parameters at a given ambient temperature.
    Based on single-diode model with temperature coefficients.
    Irradiance fixed at 1000 W/m².
    """
    cell_temp  = ambient_temp + 23          # NOCT offset approximation
    delta_t    = cell_temp - 25             # deviation from STC
    voc        = round(37.2 - 0.066 * delta_t, 1)   # -2.3 mV/°C, 60 cells
    isc        = round(8.62 + 0.003 * delta_t, 2)   # slight +ve temp coefficient
    pmax       = round(voc * isc * 0.767, 1)         # fill factor ~0.767
    efficiency = round(pmax / (1000 * 1.225) * 100, 1)  # module area 1.225 m²
    return [ambient_temp, cell_temp, voc, isc, pmax, efficiency]

def table1_preset():
    print("\n  TABLE 1 — Effect of Ambient Temperature on Output")
    print("  (Fixed Irradiance = 1000 W/m²)\n")
    headers = ["Amb Temp (°C)", "Cell Temp (°C)", "Voc (V)",
               "Isc (A)", "Pmax (W)", "Efficiency (%)"]
    widths  = [14, 15, 9, 9, 10, 15]
    rows = [calc_temperature_row(t) for t in [25, 30, 35, 40, 45, 50]]
    print_table(headers, rows, widths)

def table1_custom():
    print("\n  Enter ambient temperature values (°C), one per line.")
    print("  Type 'done' when finished.\n")
    headers = ["Amb Temp (°C)", "Cell Temp (°C)", "Voc (V)",
               "Isc (A)", "Pmax (W)", "Efficiency (%)"]
    widths  = [14, 15, 9, 9, 10, 15]
    rows = []
    while True:
        val = input("  Ambient temp (°C): ").strip()
        if val.lower() == "done":
            break
        try:
            t = float(val)
            if t < 0 or t > 80:
                print("  Please enter a value between 0 and 80 °C.")
                continue
            rows.append(calc_temperature_row(t))
        except ValueError:
            print("  Invalid input. Enter a number or 'done'.")
    if rows:
        print()
        print_table(headers, rows, widths)
    else:
        print("  No values entered.")


# ─── TABLE 2: Irradiance Effect ───────────────────────────────────────────────

def calc_irradiance_row(irradiance):
    """
    Calculate output parameters at varying irradiance.
    Cell temperature fixed at STC (25°C).
    """
    g_ratio = irradiance / 1000.0
    voc     = round(37.2 + 0.026 * 26 * (2.303) * (g_ratio ** 0.1), 1)   # log approximation
    voc     = round(33.1 + (37.2 - 33.1) * ((irradiance - 200) / 800), 1) # linear interp
    isc     = round(8.62 * g_ratio, 2)
    pmax    = round(voc * isc * 0.767, 1)
    efficiency = round(pmax / (irradiance * 1.225) * 100, 1) if irradiance > 0 else 0
    return [irradiance, voc, isc, pmax, efficiency]

def table2_preset():
    print("\n  TABLE 2 — Effect of Irradiance on Module Output")
    print("  (Fixed Cell Temperature = 25°C / STC)\n")
    headers = ["Irradiance (W/m²)", "Voc (V)", "Isc (A)", "Pmax (W)", "Efficiency (%)"]
    widths  = [18, 9, 9, 10, 15]
    rows = [calc_irradiance_row(g) for g in [200, 400, 600, 800, 1000]]
    print_table(headers, rows, widths)

def table2_custom():
    print("\n  Enter irradiance values (W/m²), one per line.")
    print("  Valid range: 100 – 1200 W/m²")
    print("  Type 'done' when finished.\n")
    headers = ["Irradiance (W/m²)", "Voc (V)", "Isc (A)", "Pmax (W)", "Efficiency (%)"]
    widths  = [18, 9, 9, 10, 15]
    rows = []
    while True:
        val = input("  Irradiance (W/m²): ").strip()
        if val.lower() == "done":
            break
        try:
            g = float(val)
            if g < 100 or g > 1200:
                print("  Please enter a value between 100 and 1200 W/m².")
                continue
            rows.append(calc_irradiance_row(g))
        except ValueError:
            print("  Invalid input. Enter a number or 'done'.")
    if rows:
        print()
        print_table(headers, rows, widths)
    else:
        print("  No values entered.")


# ─── TABLE 3: MPPT Comparison ─────────────────────────────────────────────────

MPPT_DATA = {
    "Perturb & Observe (P&O)":    {"uniform": 97.4, "monsoon": 93.2, "shading": 81.6},
    "Variable Step-Size INC":     {"uniform": 98.1, "monsoon": 96.5, "shading": 83.9},
    "PSO-Based Global MPPT":      {"uniform": 98.3, "monsoon": 97.8, "shading": 90.4},
}

def table3_preset():
    print("\n  TABLE 3 — MPPT Tracking Efficiency Comparison (%)")
    print("  Across three irradiance conditions\n")
    headers = ["MPPT Algorithm", "Uniform (%)", "Monsoon Transient (%)", "Partial Shading (%)"]
    widths  = [28, 12, 22, 20]
    rows = [[algo, d["uniform"], d["monsoon"], d["shading"]]
            for algo, d in MPPT_DATA.items()]
    print_table(headers, rows, widths)

def table3_custom():
    print("\n  Enter tracking efficiency values for a custom MPPT algorithm.\n")
    name = input("  Algorithm name: ").strip() or "Custom Algorithm"
    try:
        uniform  = float(input("  Tracking efficiency — Uniform irradiance (%): "))
        monsoon  = float(input("  Tracking efficiency — Monsoon transient (%): "))
        shading  = float(input("  Tracking efficiency — Partial shading (%): "))
    except ValueError:
        print("  Invalid input.")
        return
    headers = ["MPPT Algorithm", "Uniform (%)", "Monsoon Transient (%)", "Partial Shading (%)"]
    widths  = [28, 12, 22, 20]
    rows = [[algo, d["uniform"], d["monsoon"], d["shading"]]
            for algo, d in MPPT_DATA.items()]
    rows.append([name, round(uniform, 1), round(monsoon, 1), round(shading, 1)])
    print()
    print_table(headers, rows, widths)
    print(f"\n  Your algorithm vs best (PSO): "
          f"Uniform {round(uniform - 98.3, 1):+}% | "
          f"Monsoon {round(monsoon - 97.8, 1):+}% | "
          f"Shading {round(shading - 90.4, 1):+}%")


# ─── TABLE 4: Dust Soiling ────────────────────────────────────────────────────

def calc_dust_row(weeks, dust_density):
    """
    Calculate soiling impact given exposure duration (weeks) and dust density (g/m²).
    """
    transmittance_loss = round(dust_density * 2.49, 1)   # fitted from paper data
    power_loss         = round(transmittance_loss * 1.03, 1)
    equiv_irradiance   = round(1000 * (1 - power_loss / 100))
    if weeks < 7:
        label = f"{weeks} week{'s' if weeks > 1 else ''}"
    elif weeks < 52:
        label = f"{weeks // 4} month{'s' if weeks // 4 > 1 else ''}"
    else:
        label = f"{weeks // 52} year{'s' if weeks // 52 > 1 else ''}"
    return [label, dust_density, transmittance_loss, power_loss, equiv_irradiance]

def table4_preset():
    print("\n  TABLE 4 — Dust Soiling Impact on Module Output")
    print("  (Arid region profile, Base irradiance = 1000 W/m²)\n")
    headers = ["Exposure", "Dust (g/m²)", "Trans. Loss (%)", "Power Loss (%)", "Equiv. Irrad. (W/m²)"]
    widths  = [12, 13, 17, 15, 22]
    data = [(1, 0.8), (2, 1.6), (4, 3.5), (8, 6.1), (12, 9.0)]
    rows = [calc_dust_row(w, d) for w, d in data]
    print_table(headers, rows, widths)

def table4_custom():
    print("\n  Enter dust accumulation data to calculate soiling losses.\n")
    headers = ["Exposure", "Dust (g/m²)", "Trans. Loss (%)", "Power Loss (%)", "Equiv. Irrad. (W/m²)"]
    widths  = [12, 13, 17, 15, 22]
    rows = []
    print("  Type 'done' when finished.\n")
    while True:
        val = input("  Dust density (g/m²): ").strip()
        if val.lower() == "done":
            break
        try:
            density = float(val)
            weeks   = int(input("  Exposure duration (weeks): "))
            rows.append(calc_dust_row(weeks, density))
        except ValueError:
            print("  Invalid input.")
    if rows:
        print()
        print_table(headers, rows, widths)
    else:
        print("  No values entered.")


# ─── TABLE 5: Combined Efficiency Improvement ─────────────────────────────────

STRATEGY_DATA = [
    ["Baseline (no optimisation)",      0.0,  0.0, 0.0],
    ["Passive thermal management",       3.2,  1.4, 0.6],
    ["Advanced MPPT only",               5.8,  7.9, 2.1],
    ["Combined (thermal + MPPT)",        9.4,  9.8, 2.9],
    ["Combined + cleaning schedule",    11.7, 10.1, 3.5],
]

def table5_preset():
    print("\n  TABLE 5 — Combined Efficiency Improvement (%)")
    print("  Relative to unoptimised baseline across Indian seasons\n")
    headers = ["Optimisation Strategy", "Summer (%)", "Monsoon (%)", "Winter (%)"]
    widths  = [32, 12, 13, 12]
    print_table(headers, STRATEGY_DATA, widths)

def table5_custom():
    print("\n  Enter efficiency gains for a custom optimisation strategy.\n")
    name = input("  Strategy name: ").strip() or "Custom Strategy"
    try:
        summer  = float(input("  Summer efficiency gain (%): "))
        monsoon = float(input("  Monsoon efficiency gain (%): "))
        winter  = float(input("  Winter efficiency gain (%): "))
    except ValueError:
        print("  Invalid input.")
        return
    headers = ["Optimisation Strategy", "Summer (%)", "Monsoon (%)", "Winter (%)"]
    widths  = [32, 12, 13, 12]
    rows = STRATEGY_DATA + [[name, round(summer, 1), round(monsoon, 1), round(winter, 1)]]
    print()
    print_table(headers, rows, widths)
    best_summer = max(r[1] for r in STRATEGY_DATA)
    print(f"\n  Your strategy vs best existing (summer): {round(summer - best_summer, 1):+}%")


# ─── MENU ─────────────────────────────────────────────────────────────────────

def table_menu(number, name, preset_fn, custom_fn):
    while True:
        print(f"\n  Table {number}: {name}")
        print("  [1] Show preset data from the paper")
        print("  [2] Enter my own values")
        print("  [0] Back to main menu")
        choice = input("\n  Choice: ").strip()
        if choice == "1":
            preset_fn()
        elif choice == "2":
            custom_fn()
        elif choice == "0":
            break
        else:
            print("  Invalid choice.")

def main():
    print_header()
    tables = [
        ("Temperature Effect on Output",     table1_preset, table1_custom),
        ("Irradiance Effect on Output",       table2_preset, table2_custom),
        ("MPPT Algorithm Comparison",         table3_preset, table3_custom),
        ("Dust Soiling Impact",               table4_preset, table4_custom),
        ("Combined Efficiency Improvement",   table5_preset, table5_custom),
    ]
    while True:
        print("\n  MAIN MENU — Select a table:")
        print_divider()
        for i, (name, _, _) in enumerate(tables, 1):
            print(f"  [{i}] Table {i}: {name}")
        print("  [0] Exit")
        print_divider()
        choice = input("\n  Choice: ").strip()
        if choice == "0":
            print("\n  Goodbye!\n")
            break
        elif choice.isdigit() and 1 <= int(choice) <= len(tables):
            idx = int(choice) - 1
            table_menu(idx + 1, *tables[idx])
        else:
            print("  Invalid choice. Please enter a number from the menu.")

if __name__ == "__main__":
    main()