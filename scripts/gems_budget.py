#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Plone Mraz
# SPDX-License-Identifier: Apache-2.0
"""
GEMs budget model — mass, energy, power and data rate.

The platform specification declares envelopes rather than a configuration,
because structure, actuation and energy sit on one coupled loop. This script is
that loop, executable: give it a point and it tells you what the body weighs,
whether the design converges at all, and what the numbers cost elsewhere.

    python3 scripts/gems_budget.py                  # GEMs-v0, the root version, at its point
    python3 scripts/gems_budget.py --version v1     # GEMs-v1: versions/v1/raised.py in place of these figures
    python3 scripts/gems_budget.py --endurance 6    # a different point
    python3 scripts/gems_budget.py --json           # machine-readable
    python3 scripts/gems_budget.py --check          # verify the figures in spec/ and versions/v1/

--check recomputes the figures of both versions, each against its own chapters.

Nothing here is a design recommendation. Every operating point is the
controller's to choose; this only prices the choice.
"""

import argparse
import json
import sys
from pathlib import Path

HEIGHT_M = 1.75            # declared height, spec 00 — GEMs-v0's since 2026-12-25 (D-22); GEMs-v1's is in its raised.py
P_REF = 12.0               # W/kg in motion, decided 2026-11-24 (spec 02.2; electrical §6m)
PACK_SERIES = 12           # decided 2026-11-24 (plan D-4)
CELL_WH, CELL_V, CELL_KG = 40.26, (2.5, 3.4, 4.2), 0.102   # Amprius SA03: typical energy; empty, nominal, full; mass
E_REF = 395.0              # Wh/kg, Amprius SA03, 40.26 Wh over 102 g, decided 2026-11-24 (plan D-5)
G = 9.81
F_STR = 0.30               # structure over body, spec 02.2

_ELECTRICAL = str(Path(__file__).resolve().parent.parent / "hardware" / "electrical")
if _ELECTRICAL not in sys.path:
    sys.path.insert(0, _ELECTRICAL)
import actuator_sizing  # noqa: E402  (the torque table and the modules have one home; duplicating them here is how the two would drift)

# GEMs-v0's point (Plone, 2026-12-24). A later version's is in its raised.py.
V0_POINT = {
    "parallel": 4,         # 48 cells
    "coverage": 0.65,      # the plastic cover, share of the skin area
    "areal": 2.1,          # kg/m2: 1.8 mm at 1.18 g/cm3
    "height": HEIGHT_M,    # m
    "fixed": 15.3,         # kg, listed in hardware/simulation/body.py
    "c_rate": 3.0,         # SA03's burst, 30 s
}


def skin_area(height_m=HEIGHT_M):
    """m2 of skin: 1.8 at 1.75 m, scaled by the square."""
    return round(1.8 * (height_m / 1.75) ** 2, 2)


def sizing(version="v0"):
    """hardware/electrical/actuator_sizing.py as it stands for the version."""
    return actuator_sizing.load(version)


def point(version="v0"):
    """The version's operating point. Where no endurance is declared, it is
    what the version's pack gives its body."""
    up = actuator_sizing.raised(version)
    p = dict(V0_POINT, **(up.POINT if up else {}))
    p["cells"] = PACK_SERIES * p["parallel"]
    p["pack_kwh"], p["cells_kg"] = p["cells"] * CELL_WH / 1000.0, p["cells"] * CELL_KG
    p.setdefault("endurance", p["cells_kg"] * E_REF / (P_REF * sizing(version).REF_MASS))
    p["leg_density"], p["arm_density"] = sizing(version).densities()
    return p


def at_point(version="v0", **change):
    """The budget at the version's point, `change` put in place of its figures."""
    p = point(version)
    k = dict(f_str=F_STR, density=p["leg_density"], p=P_REF, endurance=p["endurance"], e=E_REF, coverage=p["coverage"],
             areal=p["areal"], m_fixed=p["fixed"], c_rate=p["c_rate"], density_fixed=p["arm_density"], version=version)
    return budget(**dict(k, **change))


# --------------------------------------------------------------------------
# the coupled loop  (spec 02.1)
# --------------------------------------------------------------------------

def battery_fraction(p_w_per_kg, endurance_h, e_wh_per_kg):
    """f_bat = p*t/e — the share of body mass that is battery."""
    return p_w_per_kg * endurance_h / e_wh_per_kg


def sigma_f(f_str, f_act, p_w_per_kg, endurance_h, e_wh_per_kg):
    return f_str + f_act + battery_fraction(p_w_per_kg, endurance_h, e_wh_per_kg)


def growth_factor(sf):
    """gamma = 1/(1-Sf). None when the design does not converge."""
    return None if sf >= 1.0 else 1.0 / (1.0 - sf)


def endurance_ceiling(f_str, f_act, e_wh_per_kg, p_w_per_kg):
    """t_max = (1 - f_str - f_act) * e / p — beyond this no design exists."""
    return (1.0 - f_str - f_act) * e_wh_per_kg / p_w_per_kg


def armour_mass(coverage, areal_kg_per_m2, area_m2=skin_area()):
    return area_m2 * coverage * areal_kg_per_m2


# --------------------------------------------------------------------------
# what the loop prices  (spec 02.6, 02.7, 03, 06.4)
# --------------------------------------------------------------------------

def shoulder_torque(load_kg, reach_m):
    """tau = M*g*L, spec 02.6."""
    return load_kg * G * reach_m


def actuator_mass_for_torque(torque_nm, nm_per_kg=33.0):
    return torque_nm / nm_per_kg


def source_peak_kw(pack_kwh, c_rate):
    return pack_kwh * c_rate


def self_discharge_w(pack_kwh, percent_per_month):
    return pack_kwh * 1000.0 * (percent_per_month / 100.0) / (30 * 24)


def sleep_hours(pack_kwh, floor_w):
    return pack_kwh * 1000.0 / floor_w


def joint_torque_total(body_mass_kg, version="v0"):
    """Summed peak joint torque of the declared kinematics."""
    return sum(r[3] for r in sizing(version).torque_table(body_mass_kg))


def carry_capacity(body_mass_kg, version="v0"):
    """(kg at the modules' peak, kg at their continuous torque, limiting joint),
    against the bought hip pitch and knee modules."""
    return sizing(version).carry_capacity(body_mass_kg)


def actuator_split(density, density_fixed, version="v0"):
    """f_act_s: the actuator fraction that scales with body mass (legs, trunk),
    at `density`; m_act_fixed: the actuator mass that does not (arms, wrists,
    neck), at `density_fixed`, which the loop carries in m_ext.

    The densities are no longer declared (spec 02.6, 2026-11-23): they are peak
    torque over the mass of the bought modules at the version's reference mass.
    The loop scales them linearly away from that point, which the modules,
    coming in steps, do not: away from it the figures are a first approximation."""
    per_kg, fixed = sizing(version).split()
    return per_kg / density, fixed / density_fixed


def log_bytes_per_s(dof=43, channels=4, bytes_per_sample=4, hz=500):
    return dof * channels * bytes_per_sample * hz


def gbps(bytes_per_s):
    return bytes_per_s * 8 / 1e9


# --------------------------------------------------------------------------
# a full budget at one operating point
# --------------------------------------------------------------------------

def budget(f_str, density, p, endurance, e, coverage, areal, m_fixed,
           density_fixed, kw_per_kg=4.0, c_rate=5.0, version="v0"):
    """`coverage` and `areal` are the armour's, or the plastic cover's in GEMs-v0."""
    f_act_s, m_act_fixed = actuator_split(density, density_fixed, version)
    sf = sigma_f(f_str, f_act_s, p, endurance, e)
    gamma = growth_factor(sf)
    t_max = endurance_ceiling(f_str, f_act_s, e, p)
    m_arm = armour_mass(coverage, areal, skin_area(point(version)["height"]))
    m_ext = m_arm + m_fixed + m_act_fixed

    out = {
        "version": version,
        "inputs": {
            "f_str": f_str, "density_Nm_per_kg": density,
            "density_fixed_Nm_per_kg": density_fixed, "p_W_per_kg": p,
            "endurance_h": endurance, "e_Wh_per_kg": e,
            "cover_coverage": coverage, "cover_areal_kg_per_m2": areal,
            "m_fixed_kg": m_fixed,
        },
        "f_act_scaling": round(f_act_s, 4),
        "actuator_fixed_kg": round(m_act_fixed, 2),
        "sigma_f": round(sf, 4),
        "converges": gamma is not None,
        "endurance_ceiling_h": round(t_max, 2),
        "cover_kg": round(m_arm, 2),
        "non_scaling_kg": round(m_ext, 2),
    }
    if gamma is None:
        out["verdict"] = (
            "DOES NOT CONVERGE. The scaling terms consume the whole body; "
            "nothing is left for cover, sensors or hands. This is not an "
            "expensive design, it is not a design."
        )
        return out

    m = gamma * m_ext
    m_act = m * f_act_s + m_act_fixed
    pack_kwh = m * battery_fraction(p, endurance, e) * e / 1000.0
    carry_peak, carry_rated, carry_joint = carry_capacity(m, version)
    out.update({
        "gamma": round(gamma, 2),
        "body_mass_kg": round(m, 1),
        "structure_kg": round(m * f_str, 1),
        "actuator_kg": round(m_act, 1),
        "f_act": round(m_act / m, 3),
        "battery_kg": round(m * battery_fraction(p, endurance, e), 1),
        "pack_kWh": round(pack_kwh, 2),
        "actuator_peak_kW": round(m_act * kw_per_kg, 0),
        "source_peak_kW": round(source_peak_kw(pack_kwh, c_rate), 1),
        "mass_price_per_kg_added": round(gamma, 2),
        "carry_kg_at_peak": round(carry_peak, 1),
        "carry_kg_at_rated": round(carry_rated, 1),
        "carry_limited_by": carry_joint,
    })
    out["binding_peak_limit"] = (
        "source" if out["source_peak_kW"] < out["actuator_peak_kW"] else "actuators"
    )
    return out


def print_report(b):
    i = b["inputs"]
    shell = "cover" if b["version"] == "v0" else "armour"
    print("GEMs-%s budget — one operating point" % b["version"])
    print("=" * 60)
    print("inputs   f_str %.2f  actuators %.1f Nm/kg legs and trunk, %.1f arms  p %g W/kg  t %.3g h  e %g Wh/kg"
          % (i["f_str"], i["density_Nm_per_kg"], i["density_fixed_Nm_per_kg"], i["p_W_per_kg"],
             i["endurance_h"], i["e_Wh_per_kg"]))
    print("         %s over %d%% of the skin area at %g kg/m2, fixed mass %g kg"
          % (shell, i["cover_coverage"] * 100, i["cover_areal_kg_per_m2"], i["m_fixed_kg"]))
    print()
    print("actuators  scaling part f_act_s = %.3f of body (legs, trunk)" % b["f_act_scaling"])
    print("           fixed part   %.1f kg (arms, wrists, neck) -> in m_ext" % b["actuator_fixed_kg"])
    print()
    print("loop     Sf = %.3f   (converges when Sf < 1)" % b["sigma_f"])
    print("         endurance ceiling t_max = %.1f h" % b["endurance_ceiling_h"])
    if not b["converges"]:
        print()
        print("VERDICT  " + b["verdict"])
        return
    print("         gamma = %.2f  -> every 1 kg of function costs %.2f kg of body"
          % (b["gamma"], b["gamma"]))
    print()
    print("mass     body           %6.1f kg" % b["body_mass_kg"])
    print("         structure      %6.1f kg" % b["structure_kg"])
    print("         actuators      %6.1f kg   (f_act %.2f)" % (b["actuator_kg"], b["f_act"]))
    print("         battery        %6.1f kg   (%.2f kWh)"
          % (b["battery_kg"], b["pack_kWh"]))
    print("         %-14s %6.1f kg" % (shell, b["cover_kg"]))
    print("         fixed          %6.1f kg   (compute, sensors, hands, shell, harness)" % i["m_fixed_kg"])
    print()
    print("carry    legs, limited by %s, at its peak and continuous torque:" % b["carry_limited_by"])
    for k, label in (("carry_kg_at_peak", "one stand-up or step"), ("carry_kg_at_rated", "a sustained climb")):
        v = b[k]
        print("         %-22s %s" % (label, "%.0f kg" % v if v >= 0 else "none, body over by %.0f kg" % -v))
    print()
    print("power    actuators accept %5.0f kW" % b["actuator_peak_kW"])
    print("         source delivers  %5.1f kW" % b["source_peak_kW"])
    print("         peak is limited by: %s" % b["binding_peak_limit"].upper())


# --------------------------------------------------------------------------
# --check : recompute what the specification states
# --------------------------------------------------------------------------

def _fmt(v, nd=1):
    return ("%." + str(nd) + "f") % v


def collect_v1_claims():
    """(id, file, computed string, description), GEMs-v1's chapters"""
    c = []

    V = "v1"
    at = point(V)
    a = sizing(V)
    REF_MASS, SHOULDER_TO_GRIP, ELBOW_TO_GRIP = a.REF_MASS, a.SHOULDER_TO_GRIP, a.ELBOW_TO_GRIP
    REF_ENDURANCE_H, H, AREA = at["endurance"], at["height"], skin_area(at["height"])
    DENSITY = LEG_DENSITY = at["leg_density"]
    ARM_DENSITY = at["arm_density"]
    f_act_s, m_act_fixed = actuator_split(DENSITY, ARM_DENSITY, V)
    REF = at_point(V)
    REF_M = REF["body_mass_kg"]

    # the sizing script's reference mass must be the loop's output
    c.append(("ref mass", "versions/v1/raised.py",
              '"REF_MASS": %.1f' % REF_M if abs(REF_MASS - REF_M) < 0.05 else "REF_MASS must be %.1f" % REF_M,
              "reference mass in the sizing script equals the loop's output at D-8"))
    # every bought module must still meet its joint at the loop's output
    bad, limit = a.module_check(REF_M)
    c.append(("modules", "versions/v1/raised.py",
              '"JOINT_MODULE": {' if not bad else "MODULES FAIL: " + "; ".join(bad),
              "each joint's bought module meets its joint at the reference mass"))

    # 00 / 02.4 height and skin area
    c.append(("height", "versions/v1/README.md", "%.2f m" % H, "declared height"))
    c.append(("skin area", "versions/v1/spec/02-structure-and-motion.md", "~%.1f m² for a %.2f m body" % (AREA, H), "skin area at the declared height"))

    # 02.2 the split
    c.append(("f_act_s", "versions/v1/spec/02-structure-and-motion.md",
              "**%.3f**" % f_act_s, "scaling actuator fraction, legs and trunk at the declared density"))
    c.append(("m_act_fixed", "versions/v1/spec/02-structure-and-motion.md",
              "**%.1f kg**" % m_act_fixed, "fixed actuator mass, the bought arm, wrist and neck modules"))
    c.append(("densities", "versions/v1/spec/02-structure-and-motion.md",
              "**%d Nm/kg for legs and trunk, %d Nm/kg for arms, wrists and neck**" % (round(LEG_DENSITY), round(ARM_DENSITY)),
              "the densities the bought modules give, as the sizing script derives them"))
    c.append(("f_act ref", "versions/v1/spec/02-structure-and-motion.md",
              "%.2f at the %d-hour point" % (REF["f_act"], REF_ENDURANCE_H), "f_act at the reference point"))

    # 02.3 endurance ceilings, f_str + f_act_s
    for p in (10, 12, 15, 20):
        c.append(("t_max e395 p%d" % p, "versions/v1/spec/02-structure-and-motion.md",
                  _fmt(endurance_ceiling(F_STR, f_act_s, E_REF, p)) + " h",
                  "endurance ceiling at e=395, p=%d" % p))
    for p in (10, 12, 15, 20):
        c.append(("t_max e900 p%d" % p, "versions/v1/spec/02-structure-and-motion.md",
                  _fmt(endurance_ceiling(F_STR, f_act_s, 900, p)) + " h",
                  "endurance ceiling at e=900, p=%d" % p))

    # 02.3 growth factors at e=395
    for p, t in ((10, 2), (10, 10), (12, 2), (12, 4), (12, 6), (12, 8), (12, 10), (15, 4), (15, 10), (20, 8)):
        g = growth_factor(sigma_f(F_STR, f_act_s, p, t, E_REF))
        c.append(("gamma p%d t%d" % (p, t), "versions/v1/spec/02-structure-and-motion.md",
                  _fmt(g, 1) if g else "*diverges*", "growth factor at p=%d, t=%dh" % (p, t)))

    # 02.4 armour mass, and its price at the reference point
    for cov, areal in ((0.50, 6), (0.50, 9), (0.65, 6), (0.65, 9), (0.80, 6), (0.80, 9)):
        c.append(("armour %d%% @%d" % (cov * 100, areal), "versions/v1/spec/02-structure-and-motion.md",
                  "| %.2f m² |" % (AREA * cov) if areal == 6 else "",
                  "armour area at %d%% coverage" % (cov * 100)) if areal == 6 else None)
        c.append(("armour %d%% @%d" % (cov * 100, areal), "versions/v1/spec/02-structure-and-motion.md",
                  _fmt(armour_mass(cov, areal, AREA)) + " kg",
                  "armour at %d%% coverage, %d kg/m2" % (cov * 100, areal)))
    c[:] = [x for x in c if x]
    g_ref = REF["gamma"]
    d_arm = armour_mass(0.80, 6, AREA) - armour_mass(0.50, 6, AREA)
    c.append(("gamma ref", "versions/v1/spec/02-structure-and-motion.md", "γ=%.1f" % g_ref,
              "growth factor at the reference point"))
    c.append(("armour price", "versions/v1/spec/02-structure-and-motion.md",
              "~%d kg of armour — and **~%d kg of body**" % (round(d_arm), round(d_arm * g_ref)),
              "body cost of 80% over 50% coverage at 6 kg/m2, times γ"))

    # 02.5 scaling cross-check
    scaled = 35.0 * (H / 1.2) ** 3
    c.append(("asimov scale", "versions/v1/spec/02-structure-and-motion.md",
              "`(%.2f/1.2)³ = %.2f`" % (H, (H / 1.2) ** 3), "mass scaling ratio"))
    c.append(("asimov mass", "versions/v1/spec/02-structure-and-motion.md",
              "**~%d kg** for a %.2f m body" % (round(scaled), H), "35 kg body scaled to the declared height"))

    # 02.5 mass envelope: gamma and body range per operating point
    for label, t, e in (("2h durable", 2, E_REF), ("4h durable", 4, E_REF),
                        ("8h ceiling", 8, 900), ("6h durable", 6, E_REF)):
        g = growth_factor(sigma_f(F_STR, f_act_s, P_REF, t, e))
        lo, hi = (20 + m_act_fixed) * g, (38 + m_act_fixed) * g
        c.append(("envelope %s" % label, "versions/v1/spec/02-structure-and-motion.md",
                  "| %.1f | **%d–%d kg** |" % (g, round(lo), round(hi)) if t != 6
                  else "| %.1f | %d–%d kg" % (g, round(lo), round(hi)),
                  "growth factor and body range, %s" % label))

    # 02.6 shoulder torque as a lever, M*g*L, and the sized arm joints
    for load, reach in ((5, 0.40), (15, SHOULDER_TO_GRIP), (30, SHOULDER_TO_GRIP), (50, SHOULDER_TO_GRIP)):
        t = shoulder_torque(load, reach)
        c.append(("torque %dkg %.2fm" % (load, reach), "versions/v1/spec/02-structure-and-motion.md",
                  "%d Nm (%.2f kg)" % (round(t), actuator_mass_for_torque(t, 80.0)),
                  "shoulder torque and actuator mass at 80 Nm/kg, %d kg at %.2f m" % (load, reach)))
    arms = a.arm_torques()
    for key, label in (("shoulder", "shoulder pitch"), ("shoulder_roll", "shoulder roll"), ("elbow", "elbow")):
        pay, own = arms[key]
        c.append(("sized %s" % key, "versions/v1/spec/02-structure-and-motion.md",
                  "| %d | %d | **%d Nm** |" % (round(pay), round(own), round(pay + own)),
                  "%s: payload, self-weight, total" % label))
    c.append(("grip levers", "versions/v1/spec/02-structure-and-motion.md",
              "%.2f m from the shoulder and %.2f m from the elbow" % (SHOULDER_TO_GRIP, ELBOW_TO_GRIP),
              "grip-centre levers"))
    for name, m, status, ts, te, th, tt in a.load_case_table(REF_MASS):
        c.append(("case %s" % name[:20], "versions/v1/spec/02-structure-and-motion.md",
                  "| %d | %d | %d | %d | %d |" % (round(m), round(ts), round(te), round(th), round(tt)),
                  "load case: %s" % name))

    # 02.6 the density-to-f_act mapping — the coupling that must not drift
    total_nm = joint_torque_total(REF_MASS, V)
    per_kg, fixed_nm = a.split()
    c.append(("joint torque total", "versions/v1/spec/02-structure-and-motion.md",
              "**%d Nm** summed across 31 joints at the %.1f kg" % (round(total_nm), REF_MASS),
              "summed joint torque of the declared kinematics at the reference point"))
    c.append(("torque split", "versions/v1/spec/02-structure-and-motion.md",
              "%d Nm of it scales with body mass and %d Nm does not" % (round(per_kg * REF_MASS), round(fixed_nm)),
              "the two parts of the summed torque"))
    for d in (80, 133, 150, LEG_DENSITY):
        m = per_kg * REF_MASS / d + fixed_nm / ARM_DENSITY
        c.append(("f_act @%d" % d, "versions/v1/spec/02-structure-and-motion.md",
                  ("| %d Nm/kg | %.1f kg | %.2f |" % (d, m, m / REF_MASS)) if d != LEG_DENSITY else
                  ("| the bought modules, %d Nm/kg | %.1f kg | **%.2f** |" % (round(d), m, m / REF_MASS)),
                  "actuator mass and f_act, legs and trunk at %d Nm/kg" % d))
    # 02.6 carry capacity at both operating points
    for t in (2, 4):
        b = at_point(V, endurance=float(t))
        v = b["carry_kg_at_peak"]
        c.append(("carry t%dh" % t, "versions/v1/spec/02-structure-and-motion.md",
                  ("%d-hour body at %d kg carries **%d kg**" % (t, round(b["body_mass_kg"]), round(v))) if v >= 0
                  else ("%d-hour body at %d kg carries nothing — the body alone exceeds it by %d kg" % (t, round(b["body_mass_kg"]), round(-v))),
                  "carry capacity at peak, %d h point" % t))

    # 02.7 both operating points, derived here rather than transcribed
    for t in (2, 4):
        b = at_point(V, endurance=float(t))
        m, kwh, m_act = b["body_mass_kg"], b["pack_kWh"], b["actuator_kg"]
        c.append(("body t%dh" % t, "versions/v1/spec/02-structure-and-motion.md",
                  "~%d kg" % round(m), "body mass at the %d h point" % t))
        c.append(("pack t%dh" % t, "versions/v1/spec/02-structure-and-motion.md",
                  "%.1f kWh" % kwh, "pack size at the %d h point" % t))
        c.append(("actuators t%dh" % t, "versions/v1/spec/02-structure-and-motion.md",
                  "%d–%d kW" % (round(m_act * 3), round(m_act * 5)),
                  "actuator power band at the %d h point" % t))
        for cr in (3, 5, 10):
            c.append(("source t%dh %dC" % (t, cr), "versions/v1/spec/02-structure-and-motion.md",
                      "%d kW" % round(source_peak_kw(kwh, cr)),
                      "source peak at the %d h point, %dC" % (t, cr)))

    # 05.2 tactile layout on the declared skin area
    fine_cm2, fine_d, ord_d = 500, 300, 20
    ord_cm2 = AREA * 1e4 - fine_cm2
    points = fine_cm2 * fine_d + ord_cm2 * ord_d
    tact_gbps = points * 1000 * 12 / 1e9
    c.append(("tactile area", "versions/v1/spec/05-sensing.md", "| **Total** | %.1f m² |" % AREA, "tactile total area"))
    c.append(("tactile ordinary", "versions/v1/spec/05-sensing.md", "~%s cm²" % format(int(round(ord_cm2, -2)), ","), "ordinary-region area"))
    c.append(("tactile points", "versions/v1/spec/05-sensing.md", "**~%s**" % format(int(round(points, -4)), ","), "tactile point count"))
    c.append(("tactile Gbps", "versions/v1/spec/05-sensing.md", "**%.1f Gbps** raw" % tact_gbps, "tactile raw rate"))
    c.append(("aggregate A", "versions/v1/spec/05-sensing.md", "**%.1f Gbps**" % (5.97 + tact_gbps + 3.58), "aggregate raw rate, configuration A"))
    c.append(("dense points", "versions/v1/spec/05-sensing.md", "**%d million points**" % round(24100 * AREA * 1e4 / 1e6), "points at 100x human density"))

    # 03.6 self-discharge and sleep, on the pack figure 02.7 quotes
    PACK = round(REF["pack_kWh"], 1)
    for pct in (1, 2, 3):
        c.append(("selfdisch %d%%" % pct, "versions/v1/spec/03-energy.md",
                  "%d mW" % round(self_discharge_w(PACK, pct) * 1000),
                  "self-discharge on the %.1f kWh pack at %d%%/month" % (PACK, pct)))
    base = self_discharge_w(PACK, 2)
    for extra, label in ((0.0008, "deep"), (0.0188, "passive sensing"),
                         (0.2008, "full-CSI sensing")):
        yrs = sleep_hours(PACK, base + extra) / 8760.0
        c.append(("sleep %s" % label, "versions/v1/spec/03-energy.md", "~%.1f years" % yrs,
                  "sleep duration, %s" % label))

    # 06.4 log rate at the declared joint count
    bps = log_bytes_per_s()
    c.append(("log kB/s", "spec/06-audit-surface.md", "%d kB/s" % round(bps / 1000),
              "full-tier log rate"))
    c.append(("log Mbps", "spec/06-audit-surface.md", "%.1f Mbps" % (gbps(bps) * 1000),
              "full-tier log rate in Mbps"))
    c.append(("log GB/h", "spec/06-audit-surface.md", "%.2f GB/hour" % (bps * 3600 / 1e9),
              "full-tier log volume per hour"))

    # hardware/kinematics.md — the three joint-count configurations
    for dof, label in ((31, "core only"), (41, "core + minimum hands"),
                       (43, "core + GEMs-v0's hands"),
                       (73, "core + anthropomorphic hands")):
        b = log_bytes_per_s(dof=dof)
        c.append(("log %d DOF" % dof, "hardware/kinematics.md",
                  "%d kB/s · %.1f Mbps · %.2f GB/h"
                  % (round(b / 1000), gbps(b) * 1000, b * 3600 / 1e9),
                  "log rate at %s (%d joints)" % (label, dof)))
    return c


def collect_v0_claims():
    """The figures of spec/ that follow from GEMs-v0's declaration."""
    d = str(Path(__file__).resolve().parent.parent / "hardware" / "simulation")
    if d not in sys.path:
        sys.path.insert(0, d)
    import body as v0
    a, m, c = v0.asz, v0.BODY_KG, []
    at = at_point()
    S2, S3, S4, S5 = ("spec/02-structure-and-motion.md", "spec/03-energy.md", "spec/04-shell.md", "spec/05-sensing.md")
    scaling, fixed = a.module_masses()
    fs, fb = scaling / m, v0.PACK_KG / m
    m_ext = v0.COVER_KG + v0.FIXED_KG + fixed
    gamma = growth_factor(v0.F_STR + fs + fb)

    def add(cid, path, text, desc):
        c.append(("v0 " + cid, path, text, desc))

    # the sizing script, the loop and the body declared part by part agree
    add("ref mass", "hardware/electrical/actuator_sizing.py", "REF_MASS = %.2f " % m if abs(a.REF_MASS - m) < 0.005 else "REF_MASS must be %.2f" % m, "reference mass in the sizing script")
    add("budget", S2, "| **Body** | **%.1f kg** |" % at["body_mass_kg"], "the loop at GEMs-v0's point gives the declared body")
    # 02.1-02.3 the loop
    add("loop", S2, "it is **%.1f**:" % gamma if abs(gamma * m_ext - m) < 0.05 else "THE LOOP GIVES %.1f kg" % (gamma * m_ext), "growth factor, and the loop returns the declared body")
    add("f_act_s", S2, "**%.3f** for legs and trunk" % fs, "scaling actuator fraction")
    add("m_act_fixed", S2, "**%.1f kg** of non-scaling mass" % fixed, "arm, wrist and neck modules")
    add("t_max", S2, "beyond **%.1f h** at 12 W/kg" % endurance_ceiling(v0.F_STR, fs, E_REF, 12), "endurance ceiling")
    for p, mark in ((12, "**%d W/kg**"), (15, "%d W/kg")):
        g = [growth_factor(sigma_f(v0.F_STR, fs, p, t, E_REF)) for t in (2, 4, 6, 8)]
        add("gamma p%d" % p, S2, "| " + mark % p + " | " + " | ".join("%.1f" % x for x in g) + " |", "growth factors at %d W/kg" % p)
    # 02.5 the masses
    for label, kg in (("Structure, 30% of the body", v0.F_STR * m), ("Joint modules, 31", v0.module_kg()),
                      ("Pack, %d cells" % (v0.CELLS_S * v0.CELLS_P), v0.PACK_KG), ("Plastic cover", v0.COVER_KG)):
        add(label[:14], S2, "| %s | %.1f kg |" % (label, kg), "mass: " + label)
    add("fixed", S2, "fans, harness | %.1f kg |" % v0.FIXED_KG, "mass: fixed")
    add("body", S2, "| **Body** | **%.1f kg** |" % m, "mass: body")
    bad, limit = a.module_check(m)
    over, _ = a.module_check(m * (1 + a.MARGIN))
    add("modules", S2, "the set holds up to %.1f kg, and keeps its 5%% margin up to %.1f" % (limit, limit / (1 + a.MARGIN))
        if not bad and not over else "MODULES FAIL", "the modules hold, and to what mass")
    add("same set", S2, "costs only %.1f kg of body" % (1 / (1 - v0.F_STR - v0.PACK_KG / m)), "a kilogram while no module grows")
    # 02.6 the joints
    names = {"hip_pitch": "Hip pitch ×2", "hip_roll": "Hip roll ×2", "hip_yaw": "Hip yaw ×2", "knee": "Knee ×2",
             "ankle_pitch": "Ankle pitch ×2", "ankle_roll": "Ankle roll ×2", "trunk_pitch": "Trunk pitch",
             "trunk_roll": "Trunk roll", "trunk_yaw": "Trunk yaw"}
    peak = {r[0]: r[3] / r[1] for r in a.torque_table(m)}
    for j, label in names.items():
        mod = a.module(j)
        rms = a.walk_rms(j) * m
        add(j, S2, "| %s | %d Nm | %d Nm | %s | %d / %d Nm |" % (label, round(peak[j]), round(rms), " ".join(mod[:2]), mod[2], mod[3]), "joint row: " + label)
    arms = a.arm_torques()
    for key, label in (("shoulder", "Shoulder pitch"), ("shoulder_roll", "Shoulder roll"), ("elbow", "Elbow")):
        pay, own = arms[key]
        add(key, S2, "| %s | %d | %d | **%d Nm** |" % (label, round(pay), round(own), round(pay + own)), "arm torque: " + label)
    for name, load, _, ts, te, th, tt in a.load_case_table(m):
        add("case " + name[:12], S2, "| %d | %d | %d | %d | %d |" % (round(load), round(ts), round(te), round(th), round(tt)), "load case: " + name)
    # 02.7, 03, 04, 05
    kwh = v0.PACK_WH / 1000
    add("power", S2, "**%.1f kW and %.1f kW**" % (kwh, 3 * kwh), "pack power at 1C and 3C")
    add("actuator power", S2, "%d–%d kW" % (round(3 * v0.module_kg()), round(5 * v0.module_kg())), "modules at 3-5 kW/kg")
    add("pack", S3, "**%.2f kWh**, %.1f kg of cells" % (kwh, v0.PACK_KG), "pack energy and mass")
    add("endurance", S3, "runs the %.1f kg body **%.2f h**" % (m, v0.ENDURANCE_H), "free-running time")
    add("charge", S3, "about %.1f kW" % (0.3 * kwh), "charging power at 0.3C")
    add("kneel", S4, "%.2f kN, %.2f with %g kg" % (m * G / 1000, (m + v0.HUG_KG) * G / 1000, v0.HUG_KG), "whole body on one knee")
    read = 3840 * 2160 * 30 * 12 / 1e9
    colour, depth = 1280 * 800 * 60 * 12 / 1e9, 1280 * 800 * 30 * 16 / 1e9
    raw = read + colour + depth
    add("reading", S5, "| **%.2f Gbps** |" % read, "reading camera, raw rate")
    add("colour", S5, "| %.2f Gbps |" % colour, "colour image, raw rate")
    add("depth", S5, "| %.2f Gbps |" % depth, "depth image, raw rate")
    add("raw", S5, "**%.1f Gbps raw" % (raw + 4 * 16e3 * 16 / 1e9 + 0.006), "aggregate raw rate")
    return c


def run_check(root):
    claims = collect_v0_claims() + collect_v1_claims()
    missing = []
    for cid, path, text, desc in claims:
        f = root / path
        if not f.exists():
            missing.append((cid, path, text, desc, "spec file not found"))
            continue
        if text not in f.read_text(encoding="utf-8"):
            missing.append((cid, path, text, desc, "not found in text"))

    print("GEMs budget check — %d computed figures against spec/ and versions/v1/" % len(claims))
    print("=" * 60)
    if not missing:
        print("OK  every figure recomputed here appears in the specification.")
        return 0
    for cid, path, text, desc, why in missing:
        print("MISMATCH  %-22s %s" % (cid, desc))
        print("          computed %r, %s in %s" % (text, why, path))
    print()
    print("%d of %d figures did not match." % (len(missing), len(claims)))
    print("A mismatch means the specification and this model disagree, or the")
    print("specification's wording changed. Look at both; do not assume either.")
    return 1


# --------------------------------------------------------------------------

def main(argv=None):
    ap = argparse.ArgumentParser(
        description="GEMs mass, energy and power budget.",
        epilog="A figure left out is the version's own: GEMs-v0's is a 48-cell pack, a plastic cover and 15 kg of fixed mass; "
               "GEMs-v1's is 2 h with a dock, 65%% armour and 20 kg.")
    ap.add_argument("--version", choices=actuator_sizing.VERSIONS, default="v0", help="the version of the body (default: v0, the root)")
    ap.add_argument("--f-str", type=float, help="structure mass fraction")
    ap.add_argument("--density", type=float,
                    help="leg and trunk actuator torque density, Nm/kg peak over module mass")
    ap.add_argument("--density-fixed", type=float,
                    help="arm, wrist and neck actuator torque density, Nm/kg")
    ap.add_argument("--p", type=float, help="specific power, W/kg")
    ap.add_argument("--endurance", type=float, help="free-running hours")
    ap.add_argument("--e", type=float, help="battery density, Wh/kg")
    ap.add_argument("--coverage", type=float, help="cover or armour coverage, 0-1")
    ap.add_argument("--areal", type=float, help="cover or armour areal density, kg/m2")
    ap.add_argument("--m-fixed", type=float, help="fixed non-scaling mass, kg")
    ap.add_argument("--kw-per-kg", type=float, help="actuator specific power")
    ap.add_argument("--c-rate", type=float, help="pack discharge C-rate")
    ap.add_argument("--json", action="store_true", help="machine-readable output")
    ap.add_argument("--check", action="store_true",
                    help="recompute the figures quoted in spec/ and versions/v1/ and compare")
    a = ap.parse_args(argv)

    if a.check:
        return run_check(Path(__file__).resolve().parent.parent)

    given = {k: v for k, v in vars(a).items() if v is not None and k not in ("version", "json", "check")}
    b = at_point(a.version, **given)
    if a.json:
        print(json.dumps(b, indent=2))
    else:
        print_report(b)
    return 0 if b["converges"] else 2


if __name__ == "__main__":
    sys.exit(main())
