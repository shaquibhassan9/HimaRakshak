# HimaRakshak Dynamic Evacuation Routing & Graph Impedance Engine

This document details the NetworkX graph architecture, dynamic multi-hazard edge weighting formula, choke-point detour recalculation, and emergency protocols implemented in HimaRakshak.

---

## 1. Graph Representation

The Himalayan road network is modeled as a weighted undirected graph $G = (V, E)$:
- **Vertices ($V$):** Settlements, highway junctions, bridge abutments, and designated relief shelters.
- **Edges ($E$):** Roadway segments characterized by length ($d_e$), nominal travel time ($T_e$), and localized multi-hazard vulnerability penalties.

### Monitored Corridor Nodes:
| Node ID | Settlement Name | Elevation (m) | Population | Default Haven |
| :--- | :--- | :--- | :--- | :--- |
| `vil_chamoli` | Chamoli District HQ | 1,450 | 7,850 | `shelter_chamoli_polytechnic` |
| `vil_nandaprayag` | Nandaprayag Confluence | 870 | 2,400 | `shelter_karnaprayag_inter` |
| `vil_karnaprayag` | Karnaprayag Gateway | 780 | 8,200 | `shelter_karnaprayag_inter` |
| `vil_pipalkoti` | Pipalkoti Upper Terrace | 1,260 | 3,100 | `shelter_pipalkoti_gmvn` |
| `vil_helang` | Helang Ravine Hub | 1,520 | 1,850 | `shelter_pipalkoti_gmvn` |
| `vil_joshimath` | Joshimath Ridge Town | 1,890 | 16,700 | `shelter_joshimath_ravigram` |
| `vil_gauchar` | Gauchar Airstrip Valley | 800 | 5,400 | `shelter_gauchar_airfield` |
| `vil_rudraprayag` | Rudraprayag Regional Hub | 610 | 9,300 | `shelter_rudraprayag_sports` |

---

## 2. Multi-Hazard Edge Impedance Formula

Unlike standard navigation engines (e.g., Google Maps) that optimize purely for shortest distance or fastest transit, HimaRakshak explicitly balances travel time against life-safety exposure.

For each edge $e = (u, v)$:
$$\text{Cost}(e) = T_e \times \left(1.0 + 2.0 \cdot P_{\text{flood}}(e) + 2.5 \cdot P_{\text{landslide}}(e)\right)$$

Where:
- $T_e$: Base travel time under normal dry mountain driving conditions (minutes).
- $P_{\text{flood}}(e) \in [0.0, 1.0]$: Inundation penalty based on river gorge proximity and catchment stage surge.
- $P_{\text{landslide}}(e) \in [0.0, 1.0]$: Slope instability penalty derived from active cut-slope shear stress and talus history.

### Penalization Effect:
- A flat valley highway along a surging river receives up to $+200\%$ cost penalty.
- A road under an active rockfall scarp receives up to $+250\%$ cost penalty.
- The algorithm naturally prefers ridge bypasses (e.g., MDR-27 Pokhari ridge road) when river levels rise or slopes begin failing.

---

## 3. Dynamic Road Closure & Detour Recalculation

When a landslide or flash-flood inundates a road segment:
1. The affected edge $e_{\text{choke}}$ is immediately flagged as `is_closed = True`.
2. The edge is removed from the active routing graph:
   $$E_{\text{active}} = E \setminus \{e \mid \text{is\_closed}(e) = \text{True}\}$$
3. NetworkX executes Dijkstra's algorithm on the remaining subgraph $G_{\text{active}}$.
4. **Detour Demonstration:**
   - In the hackathon scenario, closing `edge_chamoli_nandaprayag` (NH-07 gorge) instantly diverts evacuation traffic along the higher-elevation **MDR-27 Pokhari ridge bypass**, avoiding the active debris flow.

---

## 4. Emergency "NO SAFE ROUTE" Protocol

If landslides or flood inundations sever all outward arterial corridors from a community ($V_{\text{isolated}}$):
$$\nexists \text{ path in } G_{\text{active}} \text{ from } v_{\text{start}} \to v_{\text{haven}}$$

The system issues an immediate emergency override:
1. **Never advise navigating compromised roads:** Traveling on an active landslide corridor during a cloudburst is far more hazardous than remaining sheltered.
2. **Mandated Vertical Evacuation Directives:**
   - Ascend immediately to reinforced multi-story concrete structures or stable bedrock ridges at least 30m above peak river stage.
   - Do not enter motorized vehicles or attempt to ford moving water.
   - Tune to the State Disaster Response Force (SDRF) Tactical VHF Net: **158.425 MHz (Channel 4)**.
   - Await official aerial rescue staging.
