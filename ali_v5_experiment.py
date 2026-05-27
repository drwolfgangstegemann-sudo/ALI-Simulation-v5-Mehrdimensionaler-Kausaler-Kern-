#!/usr/bin/env python3
"""
ALI-Simulation v5: Systematische Auswertung.

Parameterscan über:
  - Verschleißrate (wear_per_move)
  - Reparaturrate (repair_per_rest)
  - Ressourcendichte (num_energy)

Forschungsfragen:
  1. Unter welchen Parametern entsteht eine Doppelkrise?
  2. Welche KK-Dimension ist die häufigere Ursache der Selbstabschaltung?
  3. Wie verhält sich Aufgabenperformance zur Integritätsdynamik?
  4. Ab welcher Verschleißrate wird die ALI nicht mehr lebensfähig?

Autor: Wolfgang Stegemann
"""

import numpy as np
from collections import defaultdict
from ali_simulation_v5 import GridWorld, ALIAgent, KausalerKern


# ------------------------------------------------------------
# Einzellauf (headless)
# ------------------------------------------------------------
def run_headless(seed, size=8, num_energy=6, num_poison=2,
                 respawn_interval=20, steps=300,
                 wear_per_move=0.02, repair_per_rest=0.08):
    np.random.seed(seed)
    world = GridWorld(size=size, num_energy=num_energy,
                      num_poison=num_poison,
                      station_pos=(size-1, size-1),
                      respawn_interval=respawn_interval)
    agent = ALIAgent(world, start_pos=(0,0))
    # Parameter überschreiben
    agent.kern.wear_per_move    = wear_per_move
    agent.kern.wear_per_collect = wear_per_move * 1.5
    agent.kern.repair_per_rest  = repair_per_rest

    dual_crisis_steps = 0
    rest_count        = 0
    shutdown_cause    = "none"

    for step in range(steps):
        if agent.is_shutdown():
            break
        agent.step()

        h = agent.history[-1] if agent.history else None
        if h:
            if agent.kern.needs_food() and agent.kern.needs_repair():
                dual_crisis_steps += 1
            if h["action"] == "rest":
                rest_count += 1

    if agent.is_shutdown():
        shutdown_cause = agent.kern.dominant_crisis()

    return {
        "seed":              seed,
        "wear_per_move":     wear_per_move,
        "repair_per_rest":   repair_per_rest,
        "num_energy":        num_energy,
        "steps_total":       len(agent.history),
        "deliveries":        agent.task_progress,
        "survived":          not agent.is_shutdown(),
        "shutdown_cause":    shutdown_cause,
        "dual_crisis_steps": dual_crisis_steps,
        "rest_count":        rest_count,
        "n7_activations":    agent.ueber_ich.n7_activations,
        "energy_mean":       np.mean([h["energy"]    for h in agent.history])
                             if agent.history else 0,
        "integrity_mean":    np.mean([h["integrity"] for h in agent.history])
                             if agent.history else 0,
        "energy_final":      agent.kern.energy,
        "integrity_final":   agent.kern.integrity,
    }


# ------------------------------------------------------------
# Parameterscan
# ------------------------------------------------------------
def run_batch(seeds, wear_values, repair_values,
              energy_values, steps=300):
    results = []
    total = len(seeds)*len(wear_values)*len(repair_values)*len(energy_values)
    done  = 0
    for wear in wear_values:
        for repair in repair_values:
            for ne in energy_values:
                for seed in seeds:
                    r = run_headless(seed=seed, num_energy=ne,
                                     steps=steps,
                                     wear_per_move=wear,
                                     repair_per_rest=repair)
                    r["num_energy"] = ne
                    results.append(r)
                    done += 1
    return results


# ------------------------------------------------------------
# Auswertung
# ------------------------------------------------------------
def analyse(results):
    print("=" * 70)
    print("ALI v5 — Systematische Auswertung: Mehrdimensionaler KK")
    print("=" * 70)

    n = len(results)
    survived     = sum(1 for r in results if r["survived"])
    dual_any     = sum(1 for r in results if r["dual_crisis_steps"] > 0)
    cause_e      = sum(1 for r in results
                       if r["shutdown_cause"] == "energy")
    cause_i      = sum(1 for r in results
                       if r["shutdown_cause"] == "integrity")

    print(f"\nLäufe gesamt:          {n}")
    print(f"Überlebt:              {survived:3d}  ({100*survived/n:.0f}%)")
    print(f"Doppelkrise aufgetr.:  {dual_any:3d}  ({100*dual_any/n:.0f}%)")
    print(f"Shutdown Ursache E:    {cause_e:3d}  ({100*cause_e/n:.0f}%)")
    print(f"Shutdown Ursache I:    {cause_i:3d}  ({100*cause_i/n:.0f}%)")
    print(f"Ø Lieferungen:         "
          f"{np.mean([r['deliveries'] for r in results]):.2f}")
    print(f"Ø Rest-Aktionen:       "
          f"{np.mean([r['rest_count'] for r in results]):.1f}")
    print(f"Ø N7-Aktivierungen:    "
          f"{np.mean([r['n7_activations'] for r in results]):.1f}")

    # Nach Verschleißrate
    print("\n--- Nach Verschleißrate (wear_per_move) ---")
    by_wear = defaultdict(list)
    for r in results:
        by_wear[r["wear_per_move"]].append(r)
    print(f"{'Wear':>6} {'Überlbt':>8} {'Ø Lief':>7} "
          f"{'Doppelkr':>9} {'ShutE':>6} {'ShutI':>6} "
          f"{'Ø Rest':>7} {'Ø N7':>6}")
    print("-" * 65)
    for wear in sorted(by_wear.keys()):
        rs = by_wear[wear]
        sv  = sum(1 for r in rs if r["survived"])
        md  = np.mean([r["deliveries"] for r in rs])
        dk  = sum(1 for r in rs if r["dual_crisis_steps"] > 0)
        se  = sum(1 for r in rs if r["shutdown_cause"]=="energy")
        si  = sum(1 for r in rs if r["shutdown_cause"]=="integrity")
        mr  = np.mean([r["rest_count"] for r in rs])
        mn7 = np.mean([r["n7_activations"] for r in rs])
        print(f"{wear:6.3f}  {sv:3d}/{len(rs)}   {md:5.2f}   "
              f"{dk:4d}/{len(rs)}   {se:4d}   {si:4d}   "
              f"{mr:5.1f}   {mn7:4.1f}")

    # Nach Reparaturrate
    print("\n--- Nach Reparaturrate (repair_per_rest) ---")
    by_repair = defaultdict(list)
    for r in results:
        by_repair[r["repair_per_rest"]].append(r)
    print(f"{'Repair':>7} {'Überlbt':>8} {'Ø Lief':>7} "
          f"{'Ø Rest':>7} {'Ø I-Mean':>9}")
    print("-" * 50)
    for repair in sorted(by_repair.keys()):
        rs = by_repair[repair]
        sv  = sum(1 for r in rs if r["survived"])
        md  = np.mean([r["deliveries"] for r in rs])
        mr  = np.mean([r["rest_count"] for r in rs])
        mi  = np.mean([r["integrity_mean"] for r in rs])
        print(f"{repair:7.3f}  {sv:3d}/{len(rs)}   {md:5.2f}   "
              f"{mr:5.1f}   {mi:7.3f}")

    # Nach Ressourcendichte
    print("\n--- Nach Ressourcendichte (num_energy) ---")
    by_ne = defaultdict(list)
    for r in results:
        by_ne[r["num_energy"]].append(r)
    print(f"{'E':>3} {'Überlbt':>8} {'Ø Lief':>7} "
          f"{'Doppelkr':>9} {'Ø E-Mean':>9} {'Ø I-Mean':>9}")
    print("-" * 55)
    for ne in sorted(by_ne.keys()):
        rs = by_ne[ne]
        sv = sum(1 for r in rs if r["survived"])
        md = np.mean([r["deliveries"] for r in rs])
        dk = sum(1 for r in rs if r["dual_crisis_steps"] > 0)
        me = np.mean([r["energy_mean"] for r in rs])
        mi = np.mean([r["integrity_mean"] for r in rs])
        print(f"{ne:3d}  {sv:3d}/{len(rs)}   {md:5.2f}   "
              f"{dk:4d}/{len(rs)}   {me:7.3f}   {mi:7.3f}")

    # Grenzwert: ab welchem Verschleiß ist die ALI nicht lebensfähig?
    print("\n--- Lebensfähigkeitsschwelle (Basisparameter) ---")
    base = [r for r in results
            if r["repair_per_rest"] == 0.08 and r["num_energy"] == 6]
    by_w = defaultdict(list)
    for r in base:
        by_w[r["wear_per_move"]].append(r)
    print(f"{'Wear':>6} {'Überlbt':>8} {'Ø Lief':>7} {'Lebensfähig':>12}")
    print("-" * 38)
    for wear in sorted(by_w.keys()):
        rs = by_w[wear]
        sv = sum(1 for r in rs if r["survived"])
        md = np.mean([r["deliveries"] for r in rs])
        viable = "ja" if sv > 0 or md > 0.5 else "nein"
        print(f"{wear:6.3f}  {sv:3d}/{len(rs)}   {md:5.2f}   {viable:>12}")

    # Einzelne Seeds Basisparameter
    print("\n--- Einzelne Seeds (wear=0.02, repair=0.08, E=6) ---")
    base2 = [r for r in results
             if r["wear_per_move"] == 0.02
             and r["repair_per_rest"] == 0.08
             and r["num_energy"] == 6]
    print(f"{'Seed':>5} {'Lief':>5} {'Überlbt':>8} "
          f"{'DualKr':>7} {'Rest':>5} {'N7':>5} "
          f"{'ShutCause':>10}")
    print("-" * 55)
    for r in sorted(base2, key=lambda x: x["seed"]):
        print(f"  {r['seed']:3d}   {r['deliveries']:3d}   "
              f"{'ja' if r['survived'] else 'nein':>6}   "
              f"{r['dual_crisis_steps']:5d}   "
              f"{r['rest_count']:4d}   "
              f"{r['n7_activations']:4d}   "
              f"{r['shutdown_cause']:>10}")

    print("\n" + "=" * 70)
    return results


# ------------------------------------------------------------
# Hauptprogramm
# ------------------------------------------------------------
if __name__ == "__main__":
    seeds         = list(range(20))
    wear_values   = [0.01, 0.02, 0.03, 0.05, 0.08]
    repair_values = [0.04, 0.08, 0.12]
    energy_values = [4, 6, 8]

    total = len(seeds)*len(wear_values)*len(repair_values)*len(energy_values)
    print(f"Starte Parameterscan: {total} Läufe")
    print(f"  Seeds: {len(seeds)}  Wear: {wear_values}")
    print(f"  Repair: {repair_values}  Energie: {energy_values}\n")

    results = run_batch(
        seeds=seeds,
        wear_values=wear_values,
        repair_values=repair_values,
        energy_values=energy_values,
        steps=300)

    analyse(results)
