#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Plone Mraz
# SPDX-License-Identifier: Apache-2.0
"""
Assess this repository's simulated body against the conformance protocol.

    python3 protocol/assess.py               # print the assessment
    python3 protocol/assess.py --record      # write conformance-record.md

Protocol §4 permits a simulated body to claim conformance provided the claim
says so. This tool produces that claim for the body this repository describes,
and it is written to be unflattering: where a requirement cannot be
demonstrated without hardware, it says so and does not round up.

Requirements that can be exercised now are **actually run** — the tool executes
the procedure and reports what happened. Requirements that need a physical body
carry a stated reason instead. The difference between the two is visible in
every row.
"""

from __future__ import annotations

import argparse
import sys
from dataclasses import dataclass
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
for sub in ("reference", "scripts", "hardware/electrical"):
    p = str(ROOT / sub)
    if p not in sys.path:
        sys.path.insert(0, p)

from audit_log import Agency, AuditLog, Record, Tier, verify          # noqa: E402
from agency import AgencyGate, Command, Reaction, Sample                          # noqa: E402
import gems_budget as budget                                             # noqa: E402

PROTOCOL_VERSION = "0.2"
MS = 1_000_000

MET = "MET"
MET_SIM = "MET (simulated)"
NOT_IMPL = "not implemented"
NEEDS_HW = "not demonstrable without hardware"


@dataclass
class Result:
    rid: str
    title: str
    evidence_class: str
    state: str
    note: str


# --------------------------------------------------------------------------
# executable checks
# --------------------------------------------------------------------------

def _telemetry(seq, joint=1, t=0):
    return Record(seq=seq, t_ns=t, tier=Tier.FULL, kind="joint_sample",
                  agency=Agency.BODY_CAUSED,
                  payload={"joint": joint, "pos": 0.0, "torque": 0.0})


def check_state_persists():
    log = AuditLog()
    for i in range(20):
        log.append(_telemetry(i, t=i * MS))
    log.seal_batch()
    findings = verify(log.records, log.batches)
    record = ("the record half runs: 20 records across one sealed batch, chain "
              "continuous, %d finding(s)" % len(findings))
    return NOT_IMPL, (record + "; the body-datum the loop accrues across cycles "
                      "(spec 07.4 g6, plan S-10) has no reference implementation")


def check_readable_emission():
    """C-4: the commands carried out, the reflexes run, the faculties' reactions."""
    log = AuditLog()
    log.append(Record(seq=0, t_ns=0, tier=Tier.FULL, kind="joint_sample",
                      agency=Agency.BODY_CAUSED,
                      payload={"joint": 3, "cmd": 0.1, "pos": 0.1}))
    log.append(Record(seq=1, t_ns=MS, tier=Tier.ANCHORED, kind="reflex",
                      agency=Agency.BODY_CAUSED,
                      context={"field": "scar_dominated", "trigger": "thermal",
                               "field_version": 7, "field_age_ns": 1_200_000_000}))
    log.append(Record(seq=2, t_ns=2 * MS, tier=Tier.FULL, kind="reaction",
                      agency=Agency.HOST_REACTED,
                      payload={"faculty": "drive_overcurrent", "joint": 3}))
    log.seal_batch()
    findings = verify(log.records, log.batches)
    kinds = {r.kind: r.agency for r in log.records}
    ok = (not findings and kinds.get("joint_sample") is Agency.BODY_CAUSED
          and kinds.get("reaction") is Agency.HOST_REACTED
          and bool(log.records[1].context))
    return (MET if ok else NOT_IMPL,
            "a command carried out, a reflex with its anchored context, and a "
            "declared faculty's reaction written and read back, each with its tag")


def check_history_accrues():
    log = AuditLog()
    for i in range(5):
        log.append(_telemetry(i, t=i * MS))
    gapless = [r.seq for r in log.records] == list(range(5))
    try:
        log.append(_telemetry(99))
        refused = False
    except ValueError:
        refused = True
    record = ("the log accrues gapless and refuses an out-of-order write"
              if gapless and refused else "the log failed to accrue gapless")
    return NOT_IMPL, (record + "; nothing yet gathers the body-datum from "
                      "BODY_CAUSED changes, nor shows it is never loaded "
                      "(spec 07.4 g6, plan S-10)")


def check_agency_classification():
    """protocol §7.1, both halves."""
    gate, log, seq = AgencyGate(), AuditLog(), 0
    for step in range(6):
        t = step * MS
        gate.issue(Command(t_ns=t, joint=3, position=0.1 * step,
                           velocity=1.0, torque=5.0))
        moving = Sample(t + 200_000, 3, 0.1 * step + 0.002, 1.01, 5.05)
        struck = Sample(t + 200_000, 11, 0.0, 0.0, 24.0 if step == 3 else 0.0)
        for s in (moving, struck):
            v = gate.classify(s)
            log.append(Record(seq=seq, t_ns=s.t_ns, tier=Tier.FULL,
                              kind="joint_sample", agency=v.agency,
                              payload={"joint": s.joint, "residual": v.residual,
                                       "stage": "pre_fusion"}))
            seq += 1
    moving = [r for r in log.records if r.payload["joint"] == 3]
    struck = [r for r in log.records if r.payload["joint"] == 11]
    distinguished = (all(r.agency is Agency.BODY_CAUSED for r in moving)
                     and all(r.agency is Agency.ENV_PUSHED for r in struck))
    pre_fusion = all(r.payload["stage"] == "pre_fusion" for r in log.records)
    residual_kept = all("residual" in r.payload for r in log.records)
    ok = distinguished and pre_fusion and residual_kept
    return (MET_SIM if ok else NOT_IMPL,
            "procedure §7.1 run on synthetic returns: commanded motion and "
            "applied force distinguished, tags written pre-fusion, residuals "
            "retained so the tag can be re-derived")


def check_inside_outside_separable():
    state, _ = check_agency_classification()
    return (MET_SIM if state == MET_SIM else NOT_IMPL,
            "the distinction is constructible from proprioceptive returns; "
            "demonstrated against synthetic data, not a physical push")


def check_traced_appraisal():
    def refused(**kw):
        base = dict(seq=0, t_ns=0, tier=Tier.ANCHORED, kind="reflex",
                    agency=Agency.BODY_CAUSED,
                    context={"trigger": "thermal", "field_version": 7, "field_age_ns": 1_200_000_000})
        base.update(kw)
        try:
            AuditLog().append(Record(**base))
            return False
        except ValueError:
            return True
    contextless = refused(context=None)
    undecided = refused(agency=Agency.UNDECIDED)
    no_field = refused(context={"trigger": "thermal"})
    accepted = not refused()
    ok = contextless and undecided and no_field and accepted
    return (MET if ok else NOT_IMPL,
            "a reflex without anchored context is refused at write, as is one "
            "still undecided and one that does not record the version and age "
            "of its field; no bypass path exists in the writer")


def check_declared_faculties():
    """C-17: the gate half runs; the faculties themselves need a body."""
    gate = AgencyGate(declared_faculties={"drive_overcurrent"})
    declared = gate.react(Reaction(t_ns=0, faculty="drive_overcurrent",
                                   joints=frozenset({3})))
    v_declared = gate.classify(Sample(100_000, 3, 0.0, 0.0, 9.0))
    undeclared = gate.react(Reaction(t_ns=0, faculty="unlisted",
                                     joints=frozenset({5})))
    v_undeclared = gate.classify(Sample(100_000, 5, 0.0, 0.0, 9.0))
    gate_ok = (declared and not undeclared and len(gate.undeclared) == 1
               and v_declared.agency is Agency.HOST_REACTED
               and v_undeclared.agency is Agency.ENV_PUSHED)
    run = ("the gate half runs: a declared faculty's reaction is tagged "
           "HOST_REACTED, an undeclared one is kept and explains nothing"
           if gate_ok else "the gate half failed")
    return NEEDS_HW, (run + "; a faculty that reads neither store nor cache and "
                      "acts with the Main Controller stopped needs a drive and a BMS")


def check_contact_amplitude():
    log = AuditLog()
    try:
        log.append(Record(seq=0, t_ns=0, tier=Tier.ANCHORED, kind="contact",
                          agency=Agency.BODY_CAUSED, context={"x": 1},
                          contact=True, amplitude=None))
        refused = False
    except ValueError:
        refused = True
    log.append(Record(seq=0, t_ns=0, tier=Tier.ANCHORED, kind="contact",
                      agency=Agency.BODY_CAUSED, context={"x": 1}, contact=True,
                      amplitude={"force_N": 2.4, "duration_ms": 900}))
    return (MET_SIM if refused else NOT_IMPL,
            "the recording requirement is enforced at write; the measurement "
            "it records needs instrumented contact surfaces that do not exist")


CHECKS = {
    "C-1": check_inside_outside_separable,
    "C-3": check_state_persists,
    "C-4": check_readable_emission,
    "C-6": check_history_accrues,
    "C-8": check_agency_classification,
    "C-9": check_traced_appraisal,
    "C-12": check_contact_amplitude,
    "C-17": check_declared_faculties,
}

# Requirements that cannot be exercised without a body, with the reason.
STATIC = {
    "C-2":  (NEEDS_HW, "needs a physical region that can return something other "
                       "than predicted; a simulator returns what it was written to"),
    "C-5":  (NEEDS_HW, "needs ambient physical fluctuation to be distinguishable from"),
    "C-7":  (NEEDS_HW, "needs a structure to resist with"),
    "C-10": (NEEDS_HW, "needs a radio to transmit from, a loop to write loop_state, and "
                       "a meter to measure quiescent power with"),
    "C-11": (NOT_IMPL, "tier 1 needs measured boot on GEMs's own computers and beacon, "
                       "and the list of bought nodes that are declared; tier 2 a commissioning "
                       "baseline taken from real sensors, tier 3 actuators to "
                       "challenge; none exists"),
    "C-13": (NEEDS_HW, "needs firmware on a target board"),
    "C-14": (NEEDS_HW, "needs firmware on a target board"),
    "C-15": (NOT_IMPL, "the shared time base is specified and the bus chosen; "
                       "nothing implements it"),
    "C-16": (NEEDS_HW, "needs a body that can fall"),
    "C-18": (NOT_IMPL, "no state estimator exists (plan F-4): nothing yet runs on a "
                       "loaded model, reports covariance, or keeps its innovation "
                       "out of the record as resistance"),
    "C-19": (NOT_IMPL, "the chain and the batch signing run in the reference log; "
                       "the identity key needs a secure element, and the buffer has "
                       "no acknowledgement and no full-buffer behaviour yet"),
    "C-20": (NOT_IMPL, "the unit's storage — buffer, cache, working state and "
                       "nothing else — is specified (spec 01) and not built"),
    "C-21": (NOT_IMPL, "the windows of the working state are specified (spec 05.6) "
                       "and nothing bounds them yet (plan S-1, S-3, S-9)"),
}

TITLES = {
    "C-1": ("Body differentiable", "C"),
    "C-2": ("Effective action", "M"),
    "C-3": ("State persists", "T"),
    "C-4": ("Everything leaves a trace", "T"),
    "C-5": ("Distinguishable action", "M"),
    "C-6": ("Body-datum accrues", "T"),
    "C-7": ("Withstands resistance", "D, M"),
    "C-8": ("Tagged before interpreted", "C, T"),
    "C-9": ("Three paths only", "C, T"),
    "C-10": ("Low-power trace", "M"),
    "C-11": ("Integrity attestable", "C"),
    "C-12": ("Contact amplitude recorded", "M, T"),
    "C-13": ("Balance rate ≥ 500 Hz", "M"),
    "C-14": ("Reflex latency ≤ 10 ms", "M"),
    "C-15": ("Shared time base", "M"),
    "C-16": ("Supported failure state", "C"),
    "C-17": ("Declared faculties", "D, C"),
    "C-18": ("Estimation under a given model", "T, C"),
    "C-19": ("Identity and the buffer", "T, C"),
    "C-20": ("No record on the body", "T"),
    "C-21": ("Working state", "T, C"),
}


def assess():
    results = []
    for rid in ["C-%d" % i for i in range(1, 22)]:
        title, ev = TITLES[rid]
        if rid in CHECKS:
            state, note = CHECKS[rid]()
        else:
            state, note = STATIC[rid]
        results.append(Result(rid, title, ev, state, note))
    return results


def declaration():
    b, at = budget.at_point(), budget.point()        # GEMs-v0, the root version
    total_nm = budget.joint_torque_total(b["body_mass_kg"])
    log_bps = budget.log_bytes_per_s()
    return [
        ("Version", "GEMs-v0"),
        ("Simulated or physical", "**simulated** — no physical body exists"),
        ("Mass", "%.0f kg (derived, not weighed)" % b["body_mass_kg"]),
        ("Free-running endurance", "%.2f h on %d cells, charged by cable" % (at["pack_kwh"] * 1000 / (budget.P_REF * budget.sizing("v0").REF_MASS), at["cells"])),
        ("Endurance ceiling", "%.1f h" % b["endurance_ceiling_h"]),
        ("Power states supported", "none implemented"),
        ("Protection level and coverage", "its own falls and everyday knocks: certified impact protectors under a 1.8 mm plastic cover over 65% of the skin — candidates, not built"),
        ("Actuator specific torque", "a bought module declared at each joint (spec 02.6): %.0f Nm/kg legs and trunk, %.0f Nm/kg arms, wrists and neck, peak over module mass — not procured" % (at["leg_density"], at["arm_density"])),
        ("Summed joint torque", "%.0f Nm across 31 joints" % total_nm),
        ("Peak power at the source", "%.1f kW at %.0fC" % (b["source_peak_kW"], at["c_rate"])),
        ("Link bandwidth and latency", "about 1 Gbps at best by Wi-Fi 6, with 5G as fallback; delay not known — a router is chosen, none is in hand"),
        ("Sensor configuration", "43 logged joints; no sensor exists"),
        ("Aggregate raw rate", "4.2 Gbps (spec 05.4)"),
        ("Compression ratio achieved", "none — not implemented"),
        ("Compute split", "specified; nothing running"),
        ("Log rates, full tier", "%.1f Mbps, %.2f GB/h"
         % (budget.gbps(log_bps) * 1000, log_bps * 3600 / 1e9)),
        ("Contact surfaces instrumented", "none"),
    ]


def render(results, decl):
    counts = {}
    for r in results:
        counts[r.state] = counts.get(r.state, 0) + 1
    lines = []
    A = lines.append
    A("# Conformance record")
    A("")
    A("**This is a self-declared claim for a simulated body.** Protocol §4 permits "
      "one provided the claim says so; this is that statement. No physical body "
      "exists, so no row below carries physical evidence.")
    A("")
    A("Generated by [`assess.py`](assess.py) — do not hand-edit.")
    A("")
    A("| | |")
    A("|---|---|")
    A("| Protocol version | %s |" % PROTOCOL_VERSION)
    A("| Assessment | **self-declared**, not third-party assessed |")
    A("| Date | %s |" % date.today().isoformat())
    A("| Commissioning baseline | none — no hardware to baseline |")
    A("| SHOULDs overridden | none |")
    A("")
    A("## Result")
    A("")
    A("| State | Count |")
    A("|---|---|")
    for k in (MET, MET_SIM, NOT_IMPL, NEEDS_HW):
        A("| %s | %d |" % (k, counts.get(k, 0)))
    A("| **Total** | **%d** |" % len(results))
    A("")
    A("**This body does not conform.** Protocol §4 is explicit that partial "
      "conformance is not a conformance claim but a gap list, and that is what "
      "this document is. It is published because a precise gap list is more use "
      "than a vague disclaimer.")
    A("")
    A("## Requirements")
    A("")
    A("| # | Requirement | Evidence | State | Note |")
    A("|---|---|---|---|---|")
    for r in results:
        A("| **%s** | %s | %s | %s | %s |"
          % (r.rid, r.title, r.evidence_class, r.state, r.note))
    A("")
    A("## Declaration (protocol §8)")
    A("")
    A("Figures are derived from the specification and the budget model, never "
      "measured.")
    A("")
    A("| Declared | Value |")
    A("|---|---|")
    for k, v in decl:
        A("| %s | %s |" % (k, v))
    A("")
    A("## What the gaps cluster into")
    A("")
    A("The requirements that cannot be demonstrated fall into five groups. Four "
      "are each one purchase away from being testable; the fifth is reference "
      "code not yet written, and needs no purchase:")
    A("")
    A("| Group | Requirements | What it would take |")
    A("|---|---|---|")
    A("| A target board and firmware | C-13, C-14, C-15 | one compute module and a bus interface |")
    A("| Sensors, contact surfaces and a drive's faculties | C-2, C-5, C-12, C-17 | one instrumented joint with force sensing, on a bought drive with its protections |")
    A("| Structure | C-7, C-16 | one limb that can be loaded and dropped |")
    A("| Root of trust and radio | C-10, C-11, C-19 | a secure element and a low-power radio |")
    A("| Reference code | C-3, C-6, C-18, C-19, C-20, C-21 | the body-datum (S-10), the estimator (F-4), acknowledgement in the buffer, the unit's storage and its windows |")
    A("")
    A("The cheapest is the reference code, which costs only work; of the purchases, "
      "the cheapest is the root of trust and radio, and the one that unblocks the "
      "most rows is the first.")
    return "\n".join(lines) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[1])
    ap.add_argument("--record", action="store_true",
                    help="write protocol/conformance-record.md")
    a = ap.parse_args(argv)

    # Windows consoles default to a codepage that cannot print the symbols the
    # requirement titles use. Degrade the console, never the written record.
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

    results = assess()
    counts = {}
    for r in results:
        counts[r.state] = counts.get(r.state, 0) + 1

    print("Conformance assessment — simulated body, protocol v%s" % PROTOCOL_VERSION)
    print("=" * 72)
    for r in results:
        print("  %-5s %-42s %s" % (r.rid, r.title, r.state))
    print("-" * 72)
    for k in (MET, MET_SIM, NOT_IMPL, NEEDS_HW):
        print("  %-34s %d" % (k, counts.get(k, 0)))
    print()
    print("  Does this body conform?  NO — %d of %d requirements unmet."
          % (len(results) - counts.get(MET, 0) - counts.get(MET_SIM, 0), len(results)))

    if a.record:
        out = Path(__file__).with_name("conformance-record.md")
        out.write_text(render(results, declaration()), encoding="utf-8",
                       newline="\n")
        print("\n  Wrote %s" % out.name)
    return 0


if __name__ == "__main__":
    sys.exit(main())
