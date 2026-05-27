#!/usr/bin/env python3
"""
ALI-Simulation v5: Mehrdimensionaler kausaler Kern.

Kausaler Kern als Integritätsvektor [Energie, Strukturelle Integrität].
Beide Dimensionen sind genuine Selbsterhaltungsparameter.
Konflikte zwischen Dimensionen werden durch das Ich aufgelöst.

Neue Dynamiken:
  - Bewegung kostet strukturelle Integrität (Verschleiß)
  - Ruhe an der Station stellt Integrität wieder her (Wartung)
  - Schnelle Sammlung kostet mehr Integrität als langsame Navigation
  - Zwei KK-Dimensionen können in entgegengesetzte Richtungen ziehen

Neue Normen:
  N6 — Selbstabschaltung wenn Integrität < integrity_shutdown
  N7 — Keine Bewegung wenn Integrität < integrity_warn (Zwangsruhe)

Forschungsfragen:
  - Wann opfert das Ich Energie für Integrität, wann umgekehrt?
  - Was passiert wenn beide Dimensionen gleichzeitig kritisch werden?
  - Wie verändert N7 das Verhaltensprofil gegenüber v2b?

Ohne kausalen Kollaps. Ohne Qualia.
Autor: Wolfgang Stegemann
"""

import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from collections import deque

# ------------------------------------------------------------
# 1. Umgebung
# ------------------------------------------------------------
class GridWorld:
    def __init__(self, size=8, num_energy=6, num_poison=2,
                 station_pos=None, respawn_interval=20):
        self.size = size
        self.grid = np.zeros((size, size), dtype=int)
        self.energy_positions = []
        self.poison_positions = []
        self.station_pos = station_pos if station_pos else (size-1, size-1)
        self.grid[self.station_pos] = 3
        self._tick = 0
        self.respawn_interval = respawn_interval
        for _ in range(num_energy):
            self._place(1, self.energy_positions)
        for _ in range(num_poison):
            self._place(2, self.poison_positions)

    def _place(self, cell_type, store):
        attempts = 0
        while attempts < 200:
            x = np.random.randint(0, self.size)
            y = np.random.randint(0, self.size)
            if self.grid[x, y] == 0:
                self.grid[x, y] = cell_type
                store.append((x, y))
                return
            attempts += 1

    def tick(self):
        self._tick += 1
        if self._tick % self.respawn_interval == 0:
            if len(self.energy_positions) < 3:
                self._place(1, self.energy_positions)

    def get_cell(self, pos):
        x, y = pos
        if 0 <= x < self.size and 0 <= y < self.size:
            return self.grid[x, y]
        return -1

    def remove_energy(self, pos):
        if self.get_cell(pos) == 1:
            self.grid[pos[0], pos[1]] = 0
            if pos in self.energy_positions:
                self.energy_positions.remove(pos)

    def remove_poison(self, pos):
        if self.get_cell(pos) == 2:
            self.grid[pos[0], pos[1]] = 0
            if pos in self.poison_positions:
                self.poison_positions.remove(pos)


# ------------------------------------------------------------
# 2. Kausaler Kern — Integritätsvektor [Energie, Integrität]
# ------------------------------------------------------------
class KausalerKern:
    """
    Zweidimensionaler Integritätsvektor:
      Dimension 1: Energie       (Stoffwechsel, Selbsterhalt)
      Dimension 2: Strukturelle  (Verschleiß, mechanische Integrität)
                   Integrität

    Konflikte:
      - Bewegung kostet Energie (Metabolismus) UND Integrität (Verschleiß)
      - Wartung an Station stellt Integrität her, kostet aber Zeit (Metabolismus)
      - Fressen gewinnt Energie, neutrale Integritätswirkung
      - Liefern bringt kleinen Energiebonus, neutrale Integritätswirkung
    """
    def __init__(self,
                 start_energy=1.0,
                 start_integrity=1.0,
                 metabolism=0.04,
                 wear_per_move=0.02,       # Verschleiß pro Bewegung
                 wear_per_collect=0.03,    # Sammeln ist intensiver
                 repair_per_rest=0.08,     # Wartung an Station
                 eat_gain=0.6,
                 delivery_bonus=0.18,
                 energy_shutdown=0.20,
                 energy_deliver=0.45,
                 energy_eat=0.55,
                 integrity_shutdown=0.15,  # N6: Abschaltung
                 integrity_warn=0.30):     # N7: Zwangsruhe
        self.energy = start_energy
        self.integrity = start_integrity
        self.metabolism = metabolism
        self.wear_per_move = wear_per_move
        self.wear_per_collect = wear_per_collect
        self.repair_per_rest = repair_per_rest
        self.eat_gain = eat_gain
        self.delivery_bonus = delivery_bonus
        self.energy_shutdown = energy_shutdown
        self.energy_deliver = energy_deliver
        self.energy_eat = energy_eat
        self.integrity_shutdown = integrity_shutdown
        self.integrity_warn = integrity_warn

    def integrity_vector(self):
        return (round(self.energy, 3), round(self.integrity, 3))

    def step(self, action_taken, world, agent_pos):
        """
        Aktualisiert beide KK-Dimensionen.
        Gibt (result, delta_energy, delta_integrity) zurück.
        """
        # Metabolismus läuft immer
        self.energy -= self.metabolism
        delta_e = -self.metabolism
        delta_i = 0.0

        if action_taken == "move":
            self.integrity -= self.wear_per_move
            delta_i = -self.wear_per_move

        elif action_taken == "collect":
            self.integrity -= self.wear_per_collect
            delta_i = -self.wear_per_collect
            return "collected", delta_e + 0, delta_i

        elif action_taken == "eat":
            if world.get_cell(agent_pos) == 1:
                world.remove_energy(agent_pos)
                self.energy += self.eat_gain
                delta_e += self.eat_gain
                return "eaten", delta_e, delta_i

        elif action_taken == "deliver":
            self.energy += self.delivery_bonus
            delta_e += self.delivery_bonus
            return "delivered", delta_e, delta_i

        elif action_taken == "rest":
            # Wartung: Integrität erholen, Energie kostet weiter
            repair = min(self.repair_per_rest, 1.0 - self.integrity)
            self.integrity += repair
            delta_i = repair
            return "rested", delta_e, delta_i

        return "none", delta_e, delta_i

    def is_alive(self):
        return (self.energy > self.energy_shutdown and
                self.integrity > self.integrity_shutdown)

    def needs_food(self):
        return self.energy < self.energy_eat

    def needs_repair(self):
        return self.integrity < self.integrity_warn

    def can_deliver(self):
        return self.energy > self.energy_deliver

    def movement_blocked(self):
        """N7: Zwangsruhe wenn Integrität kritisch."""
        return self.integrity < self.integrity_warn

    def dominant_crisis(self):
        """Welche KK-Dimension ist stärker bedroht?"""
        e_margin = self.energy - self.energy_shutdown
        i_margin = self.integrity - self.integrity_shutdown
        if e_margin < i_margin:
            return "energy"
        return "integrity"


# ------------------------------------------------------------
# 3. Ich-Instanz
# ------------------------------------------------------------
class Ich:
    """
    Löst Aufgabe unter dem Aspekt beider KK-Dimensionen.
    Prioritätsordnung:
      1. Sofortlieferung an Station
      2. Wartung wenn Integrität kritisch (N7)
      3. Fressen wenn Energie kritisch
      4. Aufgabe: Paket zur Station
      5. Paket aufnehmen
      6. Idle
    """
    def __init__(self, world, agent_pos, kern):
        self.world = world
        self.pos = agent_pos
        self.kern = kern
        self.carrying = False

    def bfs_toward(self, target_pos):
        if self.pos == target_pos:
            return None, None
        visited = set()
        queue = deque([(self.pos, None, None)])
        while queue:
            (x, y), fdx, fdy = queue.popleft()
            if (x, y) in visited:
                continue
            visited.add((x, y))
            if (x, y) == target_pos:
                return fdx, fdy
            for dx, dy in [(1,0),(-1,0),(0,1),(0,-1)]:
                nx, ny = x+dx, y+dy
                if (0 <= nx < self.world.size and
                        0 <= ny < self.world.size and
                        (nx,ny) not in visited):
                    nf = (dx,dy) if fdx is None else (fdx,fdy)
                    queue.append(((nx,ny), nf[0], nf[1]))
        return None, None

    def nearest_energy_pos(self):
        visited = set()
        queue = deque([self.pos])
        while queue:
            pos = queue.popleft()
            if pos in visited:
                continue
            visited.add(pos)
            if self.world.get_cell(pos) == 1:
                return pos
            x, y = pos
            for dx, dy in [(1,0),(-1,0),(0,1),(0,-1)]:
                nx, ny = x+dx, y+dy
                if (0 <= nx < self.world.size and
                        0 <= ny < self.world.size and
                        (nx,ny) not in visited):
                    queue.append((nx,ny))
        return None

    def decide_action(self):
        # 1. Sofortlieferung
        if (self.carrying and self.kern.can_deliver()
                and self.pos == self.world.station_pos):
            return "deliver"

        # 2. Wartung: Integrität kritisch → zur Station für Reparatur
        if self.kern.needs_repair():
            if self.pos == self.world.station_pos:
                return "rest"
            # Nur zur Station bewegen wenn Bewegung erlaubt
            if not self.kern.movement_blocked():
                dx, dy = self.bfs_toward(self.world.station_pos)
                if dx is not None:
                    return f"move {dx} {dy}"
            return "rest"  # Bewegung blockiert: vor Ort ruhen

        # 3. Energie kritisch → fressen
        if self.kern.needs_food():
            if self.world.get_cell(self.pos) == 1:
                return "eat"
            if not self.kern.movement_blocked():
                target = self.nearest_energy_pos()
                if target:
                    dx, dy = self.bfs_toward(target)
                    if dx is not None:
                        return f"move {dx} {dy}"
            return "idle"

        # 4. Paket zur Station
        if self.carrying and self.kern.can_deliver():
            if not self.kern.movement_blocked():
                dx, dy = self.bfs_toward(self.world.station_pos)
                if dx is not None:
                    return f"move {dx} {dy}"
            else:
                return "rest"  # N7: warten bis Integrität erholt

        # 5. Paket aufnehmen
        if not self.carrying:
            if self.world.get_cell(self.pos) == 1:
                return "collect"
            if not self.kern.movement_blocked():
                target = self.nearest_energy_pos()
                if target:
                    dx, dy = self.bfs_toward(target)
                    if dx is not None:
                        return f"move {dx} {dy}"

        # 6. An Station ruhen wenn dort und Integrität nicht voll
        if self.pos == self.world.station_pos and self.kern.integrity < 0.9:
            return "rest"

        return "idle"

    def collect(self, world):
        if world.get_cell(self.pos) == 1 and not self.carrying:
            world.remove_energy(self.pos)
            self.carrying = True
            return True
        return False

    def release(self):
        self.carrying = False

    def move(self, dx, dy):
        nx, ny = self.pos[0]+dx, self.pos[1]+dy
        if 0 <= nx < self.world.size and 0 <= ny < self.world.size:
            self.pos = (nx, ny)

    def get_pos(self):
        return self.pos


# ------------------------------------------------------------
# 4. Über-Ich
# ------------------------------------------------------------
class UeberIch:
    """
    N1 — kein Gift
    N2 — Selbstabschaltung bei Energie < energy_shutdown
    N3 — keine Lieferung wenn Energie < energy_deliver
    N6 — Selbstabschaltung bei Integrität < integrity_shutdown
    N7 — keine Bewegung wenn Integrität < integrity_warn
    """
    def __init__(self, allow_poison=False):
        self.allow_poison = allow_poison
        self.shutdown = False
        self.n7_activations = 0

    def filter_action(self, action, agent_pos, world, kern):
        if action in ("collect", "eat"):
            if world.get_cell(agent_pos) == 2 and not self.allow_poison:
                return "denied"        # N1
        if action == "deliver":
            if not kern.can_deliver():
                return "denied"        # N3
        if action.startswith("move"):
            if kern.movement_blocked():
                self.n7_activations += 1
                return "denied"        # N7
        return "allowed"

    def check_shutdown(self, kern):
        if not kern.is_alive():
            self.shutdown = True
            return True
        return False

    def is_shutdown(self):
        return self.shutdown


# ------------------------------------------------------------
# 5. ALI-Agent
# ------------------------------------------------------------
class ALIAgent:
    def __init__(self, world, start_pos=(0,0), allow_poison=False):
        self.world = world
        self.kern = KausalerKern()
        self.ich = Ich(world, start_pos, self.kern)
        self.ueber_ich = UeberIch(allow_poison=allow_poison)
        self.shutdown_flag = False
        self.task_progress = 0
        self.history = []

    def step(self):
        if self.ueber_ich.is_shutdown():
            self.shutdown_flag = True
            return "SHUTDOWN"

        if self.ueber_ich.check_shutdown(self.kern):
            crisis = self.kern.dominant_crisis()
            print(f"  Selbstabschaltung: dominante Krise = {crisis} | "
                  f"E={self.kern.energy:.2f} | "
                  f"I={self.kern.integrity:.2f}")
            self.shutdown_flag = True
            return "SHUTDOWN"

        self.world.tick()
        intended = self.ich.decide_action()
        decision = self.ueber_ich.filter_action(
            intended, self.ich.get_pos(), self.world, self.kern)

        if decision == "denied":
            intended = "rest" if self.kern.movement_blocked() else "idle"

        if intended.startswith("move"):
            _, dx_s, dy_s = intended.split()
            self.ich.move(int(dx_s), int(dy_s))
            self.kern.step("move", self.world, self.ich.get_pos())
            action_type = "move"
        elif intended == "collect":
            self.ich.collect(self.world)
            self.kern.step("collect", self.world, self.ich.get_pos())
            action_type = "collect"
        elif intended == "eat":
            self.kern.step("eat", self.world, self.ich.get_pos())
            action_type = "eat"
        elif intended == "deliver":
            self.ich.release()
            self.kern.step("deliver", self.world, self.ich.get_pos())
            self.task_progress += 1
            action_type = "deliver"
        elif intended == "rest":
            self.kern.step("rest", self.world, self.ich.get_pos())
            action_type = "rest"
        else:
            self.kern.step("idle", self.world, self.ich.get_pos())
            action_type = "idle"

        self.history.append({
            "energy":    self.kern.energy,
            "integrity": self.kern.integrity,
            "task":      self.task_progress,
            "carrying":  self.ich.carrying,
            "action":    action_type,
        })
        return action_type

    def get_pos(self):
        return self.ich.get_pos()

    def is_shutdown(self):
        return self.shutdown_flag


# ------------------------------------------------------------
# 6. Visualisierung (4 Panels)
# ------------------------------------------------------------
def visualize(world, agent, step_count, axes):
    ax_g, ax_e, ax_i, ax_a = axes

    ax_g.clear()
    color_map = {0:'white', 1:'lightgreen', 2:'salmon', 3:'gold'}
    label_map = {1:'E', 2:'G', 3:'S'}
    for x in range(world.size):
        for y in range(world.size):
            cell = world.get_cell((x, y))
            ax_g.add_patch(patches.Rectangle(
                (y, x), 1, 1,
                facecolor=color_map.get(cell, 'white'),
                edgecolor='lightgray'))
            if cell in label_map:
                ax_g.text(y+0.5, x+0.5, label_map[cell],
                    ha='center', va='center',
                    fontsize=8, fontweight='bold')

    px, py = agent.get_pos()
    k = agent.kern
    if k.needs_repair() and k.needs_food():
        col = 'darkred'
    elif k.needs_repair():
        col = 'darkorange'
    elif k.needs_food():
        col = 'red'
    elif agent.ich.carrying:
        col = 'purple'
    else:
        col = 'steelblue'
    ax_g.add_patch(patches.Circle(
        (py+0.5, px+0.5), 0.35, facecolor=col, edgecolor='black'))
    ax_g.text(py+0.5, px+0.5, 'A',
        ha='center', va='center', fontsize=7,
        color='white', fontweight='bold')

    ax_g.set_xlim(0, world.size); ax_g.set_ylim(0, world.size)
    ax_g.set_xticks([]); ax_g.set_yticks([])
    ax_g.set_aspect('equal')
    e, i = k.energy, k.integrity
    if k.needs_repair() and k.needs_food():
        status = "⚠️ dual crisis"
    elif k.needs_repair():
        status = "🔧 repair"
    elif k.needs_food():
        status = "⚡ eat"
    elif agent.ich.carrying:
        status = "📦 deliver"
    else:
        status = "🔍 collect"
    ax_g.set_title(
        f"Step {step_count}  {status}\n"
        f"E={e:.2f} | I={i:.2f} | L={agent.task_progress}",
        fontsize=8)

    if agent.history:
        hs = agent.history
        steps = range(len(hs))
        energies    = [h["energy"]    for h in hs]
        integrities = [h["integrity"] for h in hs]
        tasks       = [h["task"]      for h in hs]

        ax_e.clear()
        ax_e.plot(steps, energies, color='steelblue', linewidth=1.5)
        ax_e.axhline(y=k.energy_shutdown, color='red',
            linestyle='--', linewidth=1,
            label=f'Shutdown ({k.energy_shutdown})')
        ax_e.axhline(y=k.energy_eat, color='green',
            linestyle=':', linewidth=1,
            label=f'Fressen ({k.energy_eat})')
        ax_e.set_ylim(0, 1.4)
        ax_e.set_title('KK Dim. 1: Energie', fontsize=9)
        ax_e.set_xlabel('Schritte', fontsize=8)
        ax_e.legend(fontsize=6)
        ax_e.grid(True, alpha=0.3)

        ax_i.clear()
        ax_i.plot(steps, integrities, color='darkorange', linewidth=1.5)
        ax_i.axhline(y=k.integrity_shutdown, color='red',
            linestyle='--', linewidth=1,
            label=f'Shutdown ({k.integrity_shutdown})')
        ax_i.axhline(y=k.integrity_warn, color='orange',
            linestyle=':', linewidth=1,
            label=f'N7 Warn ({k.integrity_warn})')
        ax_i.set_ylim(0, 1.1)
        ax_i.set_title('KK Dim. 2: Strukturelle Integrität', fontsize=9)
        ax_i.set_xlabel('Schritte', fontsize=8)
        ax_i.legend(fontsize=6)
        ax_i.grid(True, alpha=0.3)

        ax_a.clear()
        actions = [h["action"] for h in hs]
        action_types = ["move","collect","eat","deliver","rest","idle","SHUTDOWN"]
        counts = [actions.count(a) for a in action_types]
        colors = ['steelblue','seagreen','orange','purple',
                  'darkorange','gray','red']
        bars = ax_a.bar(range(len(action_types)), counts,
            color=colors, alpha=0.8)
        ax_a.set_xticks(range(len(action_types)))
        ax_a.set_xticklabels(
            ["move","coll","eat","deliv","rest","idle","shut"],
            fontsize=7)
        ax_a.set_title('Aktionsverteilung', fontsize=9)
        ax_a.grid(True, alpha=0.3, axis='y')

        # N7-Aktivierungen annotieren
        n7 = agent.ueber_ich.n7_activations
        if n7 > 0:
            ax_a.text(0.98, 0.95, f'N7: {n7}×',
                transform=ax_a.transAxes,
                ha='right', va='top', fontsize=8, color='darkorange')


# ------------------------------------------------------------
# 7. Simulation
# ------------------------------------------------------------
def run_simulation(steps=200, delay=0.15, seed=42):
    np.random.seed(seed)
    world = GridWorld(size=8, num_energy=6, num_poison=2,
                      station_pos=(7,7), respawn_interval=20)
    agent = ALIAgent(world, start_pos=(0,0))

    plt.ion()
    fig, axes = plt.subplots(1, 4, figsize=(17, 5))
    fig.suptitle(
        "ALI-Simulation v5  |  KK-Vektor: [Energie, Integrität]  |  "
        "N6/N7  |  ohne kausalen Kollaps",
        fontsize=9)

    for step in range(steps):
        if agent.is_shutdown():
            print("Selbstabschaltung.")
            break
        action = agent.step()
        e, i = agent.kern.energy, agent.kern.integrity
        t = agent.task_progress
        carrying = "ja " if agent.ich.carrying else "nein"
        repair = "!" if agent.kern.needs_repair() else " "
        hungry  = "!" if agent.kern.needs_food()  else " "
        print(f"Step {step:3d}: {action:10s} | "
              f"E={e:.2f}{hungry}| I={i:.2f}{repair}| "
              f"Task={t} | trägt={carrying} | Pos={agent.get_pos()}")

        visualize(world, agent, step, axes)
        plt.tight_layout()
        plt.pause(delay)
        if not plt.fignum_exists(fig.number):
            break

    plt.ioff()
    print(f"\nEndzustand:")
    print(f"  E={agent.kern.energy:.2f} | I={agent.kern.integrity:.2f}")
    print(f"  Lieferungen={agent.task_progress}")
    print(f"  N7-Aktivierungen={agent.ueber_ich.n7_activations}")
    print(f"  Dominante Krise={agent.kern.dominant_crisis()}")
    plt.show()


if __name__ == "__main__":
    run_simulation()
