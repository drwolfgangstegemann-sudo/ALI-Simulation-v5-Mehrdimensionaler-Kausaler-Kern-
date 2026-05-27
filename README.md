# ALI-Simulation v5: Mehrdimensionaler Kausaler Kern

**Energie und strukturelle Integrität als konkurrierende Selbsterhaltungsdimensionen.**
Der kausale Kern wird vom skalaren Energiewert zum zweidimensionalen Integritätsvektor.

Ohne kausalen Kollaps. Ohne Qualia.

---

## Einordnung

| Version | Inhalt | GitHub |
|---------|--------|--------|
| v1 | Einzelagent, skalarer KK | [Link](https://github.com/drwolfgangstegemann-sudo/ALI-Simulation-Ein-minimalistischer-Prototyp-einer-Artificial-Local-Intelligence) |
| v2b | Architektonisch bereinigt | [Link](https://github.com/drwolfgangstegemann-sudo/ALI-Simulation-v2-Kausaler-Kern-als-operatives-Prinzip) |
| v3 | Zwei Agenten, N5 | [Link](https://github.com/drwolfgangstegemann-sudo/ALI-Simulation-v3-Zwei-Agenten-Ressourcenkonkurrenz-und-N5) |
| v4 | Q-Learning Ich | [Link](https://github.com/drwolfgangstegemann-sudo/ALI-Simulation-v4-Lernfaehige-Ich-Instanz-Q-Learning) |
| **v5** | **Mehrdimensionaler KK** | **dieses Repository** |

Zugehörige Zenodo-Publikation:
Stegemann, W. (2026). *The Multi-Dimensional Causal Core.* [DOI folgt]

---

## Was neu ist in v5

Der kausale Kern ist nicht mehr ein skalarer Energiewert, sondern ein
**Integritätsvektor mit zwei Dimensionen**:

| Dimension | Dynamik | Kontrollierbarkeit |
|-----------|---------|-------------------|
| **Energie** | sinkt durch Metabolismus, steigt durch Fressen/Lieferung | umweltabhängig |
| **Strukturelle Integrität** | sinkt durch Bewegung (Verschleiß), steigt durch Ruhe | intern steuerbar |

Konflikte entstehen, wenn die energetisch beste Aktion strukturell teuer ist
und umgekehrt.

---

## Neue Normen

| Norm | Art | Bedingung | Reaktion |
|------|-----|-----------|----------|
| N6 | hart | Integrität < 0.15 | Selbstabschaltung |
| N7 | hart | Integrität < 0.30 | Bewegung blockiert |

N7 ist in der Praxis eine latente Norm: das Ich managt die Integrität
proaktiv durch Rest-Aktionen, bevor N7 ausgelöst werden müsste.

---

## Agentenfarben in der Visualisierung

| Farbe | Zustand |
|-------|---------|
| Blau | normal |
| Lila | trägt Paket |
| Rot | Energie kritisch |
| Orange | Integrität kritisch |
| Dunkelrot | Doppelkrise: beide Dimensionen kritisch |

---

## Zentrale Befunde (900 Läufe)

**Doppelkrise** tritt in 93% aller Läufe auf. Gleichzeitige Kritikalität beider
KK-Dimensionen ist ein strukturelles Merkmal des zweidimensionalen Modells.

**Asymmetrische Kontrollierbarkeit:** Shutdown-Ursache ist in 100% der Fälle
Energiemangel, nie Integritätsversagen. Integrität ist intern steuerbar (Ruhe),
Energie ist umweltabhängig (Fressen).

**Präventive Normkonformität:** N7 wird nie aktiviert, weil das Ich die
Integritätsschwelle antizipiert und vorher ruht. Erstmaliger Nachweis
präventiver statt reaktiver Normkonformität in der Simulationsreihe.

**Gradueller Lebensfähigkeitsverlust:** Keine scharfe Schwelle zwischen
0.01 und 0.08 Verschleißrate. Performance sinkt kontinuierlich.

---

## Simulation starten

```bash
pip install numpy matplotlib
python ali_simulation_v5.py
```

Vier Panels: Gitterwelt, Energieverlauf, Integritätsverlauf, Aktionsverteilung.

Systematische Auswertung (900 Läufe):

```bash
python ali_v5_experiment.py
```

---

## Parameter

In `KausalerKern()`:

```python
KausalerKern(
    wear_per_move=0.02,      # Verschleiß pro Bewegungsschritt
    wear_per_collect=0.03,   # Verschleiß beim Sammeln
    repair_per_rest=0.08,    # Reparatur pro Ruheschritt
    integrity_shutdown=0.15, # N6-Schwelle
    integrity_warn=0.30      # N7-Schwelle
)
```

---

## Dateien

| Datei | Inhalt |
|-------|--------|
| `ali_simulation_v5.py` | Simulation mit Visualisierung |
| `ali_v5_experiment.py` | Parameterscan, 900 Läufe, Auswertung |

---

## Theoretische Einordnung

v5 zeigt: Der kausale Kern als Integritätsvektor erzeugt qualitativ reichere
Dynamiken als das skalare Modell. Die beiden Dimensionen haben grundlegend
verschiedene Kontrollierbarkeitsprofile. Das Über-Ich kann latente Sicherheitsnormen
enthalten, die durch antizipatives Ich-Verhalten nie aktiviert werden müssen.

Die Reihe wird fortgesetzt mit Stufe 6: lernfähige Ich-Instanz im
zweidimensionalen KK-Framework.

---

## Autor

**Wolfgang Stegemann**
ORCID: 0009-0000-1196-1170
Zenodo: https://zenodo.org/search?q=stegemann
philosophies.de

---

## Lizenz

Creative Commons Attribution 4.0 International (CC BY 4.0)
