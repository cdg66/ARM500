# ARM-500 Rev B — mechanical loads → motor-drive electrical spec

**Status:** feasibility calculation, supersedes nothing; feeds the DRIVER/EFUSE schematic work.
**Date:** 2026-12-25
**Companion script (version-controlled inputs):** `joint_loads_revB.py`
**Inputs from:** `preliminary_mechanical_loads_revA.md` (Rev A + Addendum A), ADR-0003, ADR-0005.

## 1. Method

Per joint:

```
tau_out   = tau_gravity + (J_link + J_rotor·i²·η)·α        # rotor inertia now included (Rev A omitted it)
tau_motor = tau_out / (i·η)
I_phase   = tau_motor / Kt                                  # FOC q-axis current, A peak
P_in      = (tau_motor·ω_motor + 1.5·I_phase²·R_ph) / η_inv
I_dc_avg  = P_in / V_bus                                    # V_bus = 48 V, η_inv ≈ 0.95 assumed
```

Assumptions: η_reducer = 0.65 (unchanged placeholder), α_J2 = 2 rad/s², J2 output speed 60 °/s,
RI50 phase resistance unknown (TBD datasheet). These are estimates, not released specs.

## 2. Results — governing joints

### J2 shoulder (RO100 KV55, τ_g = 19.58 N·m, J_link = 0.953 kg·m²)

| Ratio | τ_out demand | τ_motor | % of rated torque | n_motor | I_phase @ demand | I_dc avg @ demand |
|---:|---:|---:|---:|---:|---:|---:|
| 10:1 | 21.60 N·m | 3.32 N·m | 83 % | 100 rpm | 16.6 A pk | ~2.1 A |
| **12:1** | **21.65 N·m** | **2.78 N·m** | **69 %** | **120 rpm** | **13.9 A pk** | **~1.7 A** |
| 16:1 | 21.78 N·m | 2.09 N·m | 52 % | 160 rpm | 10.5 A pk | ~1.3 A |
| 20:1 | 21.94 N·m | 1.69 N·m | 42 % | 200 rpm | 8.4 A pk | ~1.1 A |
| 24:1 | 22.14 N·m | 1.42 N·m | 36 % | 240 rpm | 7.1 A pk | ~1.0 A |

At 12:1 the reducer's idealized rated output is 4·12·0.65 = **31.2 N·m vs 21.65 N·m demand → 1.44×
continuous margin** (Rev A's 1.26× was for the RI50/72:1 case). Still modest after friction, mass
uncertainty and thermal derating — keep counterbalance/brake evaluation open. Higher ratios buy
torque margin but cost backdrivability, size and reflected inertia (τ_out grows via J_rotor·i²·η).

### J1 base yaw (RO100)

Crude yaw inertia estimate ⇒ τ_motor ≈ 0.08 N·m (<2 % rated). **J1 is not torque-limited**; its
drive sizing is inherited from the common RO100 board. Replace with CAD inertia tensor before freeze.

### J3 elbow (RI50 baseline, τ_g = 9.37 N·m)

40:1 → τ_motor 0.38 N·m = **66 % of RI50 rated**, I_phase ≈ 1.1 A pk. Marginal; if J3 also moves to
RO100, this drops below 20 %. Flag for decision.

### J4–J6 wrist (RI50)

≤22 % rated torque, ≤0.5 A pk. Comfortable.

## 3. Drive envelope set by the MOTOR, not the load

The load never demands more than ~83 % of rated torque, but the commissioning torque envelope
(ADR-0005 §5) allows up to peak. The driver must therefore be specified at the motor's published
envelope:

| Parameter | RO100 branch (J1, J2) | RI50 branch (J3–J6) | Basis |
|---|---|---|---|
| Continuous phase current | **≥ 20 A pk** (design 25 A) | ≥ 2 A pk (design 3 A) | T_rated/Kt = 4/0.2 ; 0.58/0.347 |
| Peak phase current (short duty) | **≥ 60 A pk** (design 65–70 A) | ≥ 5 A pk (design 6 A) | T_peak/Kt = 12/0.2 = 60 A |
| DC-link continuous (eFuse ILIM cont.) | **20 A** (CubeMars rated DC) | 1.7 A | manufacturer DC rating |
| DC-link peak (eFuse transient pass) | **62 A** for confirmed t_peak (CubeMars; ask duration/duty) | 4.8 A | manufacturer DC rating |
| Bus voltage | 48 V nom; device min 60 V abs + regen clamp | same | TPS1685x family max 60 V → **see §5** |
| Worst-case stall/L-R transient | I_sc = 48 V/(1.5·R_ph) ≈ **672 A** — hardware OCP must trip < 65 A in µs | similar ratio | KVL at zero speed; L=68.5 µH/phase → τ_e≈0.5 ms |

**Driver stage spec (both boards):** 3-phase NMOS half-bridge (or integrated gate driver + FETs),
Vds ≥ 80 V, Id_cont ≥ 25 A / Id_pk ≥ 70 A pulsed for the RO100 board; Rds(on) budget so that
conduction loss ≈ 3·I²·Rds ≤ ~25 W continuous at 20 A pk (⇒ ≤ ~20 mΩ per FET incl. eFuse share);
current sensing bandwidth for 60 A pk with hardware comparator OCP at the peak limit; PWM f_sw
chosen so 21 pole-pairs × 240 rpm electrical fundamental (~840 Hz) leaves ≥ 20× oversampling
(f_sw ≥ 20–40 kHz typical).

## 4. Key insight for the eFuse fix: average DC ≠ phase current

During a low-speed peak-torque transient (arm starting to lift), the DC-link average drawn from the
48 V bus is only P_in/V_bus ≈ (12 N·m × small ω + copper loss)/48 ≈ **a few amps**, while the
inverter pushes **60 A pk through the phases**. The DC-link current is chopped/buffered by the
local DC-bus capacitor bank. Consequences:

1. **Sizing the eFuse by phase current (62 A) massively over-protects the wiring** — the branch
   cable only ever carries the averaged DC current plus ripple.
2. **Sizing the eFuse by steady-state DC alone under-protects against a shorted FET** — fault
   currents are limited only by R_ph/L and reach hundreds of amps in <1 ms.
3. Therefore: **fast trip on fault (µs–ms, via drive OCP + eFuse fast-trip), slow timer on overload
   (ITIMER), and let firmware torque-limiting (I_q clamp at 60 A pk) be the primary protection for
   legitimate peaks.** This matches ADR-0003 verification item 2 ("do not substitute motor phase
   current for DC-bus current") and Addendum A4.

## 5. Recommended eFuse configuration (fixes ADR-0003 ↔ ADR-0005 contradiction)

TPS16851 has an *absolute* max output/current path rating near 20 A-class; 62 A cannot be passed by
one device even briefly beyond SOA. Options, in order of preference:

- **Option A (recommended): do not force one eFuse to carry 62 A.** Set ILIM ≈ 22–25 A (continuous
  rating + margin), ITIMER long enough for measured startup/inrush, and rely on:
  (a) firmware I_q limit ≤ 60 A pk, (b) hardware gate-driver OCP latching in µs, (c) a properly
  sized DC-bus cap bank so real battery-lead current during a 60 A phase peak stays near the
  computed average + ripple (< ILIM). Validate with measured DC-link waveforms (Addendum A6 item 7).
- **Option B: two TPS16851 in TI's documented primary/secondary parallel mode** per RO100 branch
  (J1, J2) if measured DC transients genuinely exceed 25 A — follow datasheet shared ILIM/IMON
  interlock requirements exactly. Four devices total (2×RO100 branches + singles for others) or
  six-to-eight across the arm; doubles sense/resistor count and layout area.
- **Option C: reselect a higher-current eFuse** (e.g., 80–100 A-class smart power switch) for the
  RO100 branches only; keeps single-device simplicity but breaks part commonality — needs new
  symbol/footprint and ADR update.
- **Voltage note:** TPS1685x absolute max is ~60 V. With a 48 V nominal bus plus regeneration
  pump-up, headroom is thin. Define the bus clamp (brake resistor / TVS / active clamp) and confirm
  worst-case V_bus (cold battery, regen into stiff supply) < device rating at all temperatures.
- RI50 branches (J3–J6): single TPS16851 at ILIM ≈ 3–5 A is fine as-is; no parallel needed.

## 6. What this unblocks in the PCB (WIP sheets)

1. `DRIVER.kicad_sch`: pick 80 V / ≥70 A pulsed MOSFET pair, 0.5–1 mΩ shunts (or inline sense) for
   ±70 A, gate driver with hardwired INH/torque-inhibit per ADR-0002, comparator OCP threshold =
   65 A pk mapped to shunt.
2. `EFUSE.kicad_sch`: implement Option A first (single device, ILIM 22–25 A, tunable RTN/timer
   resistors, test points for IMON); leave footprints for Option B second device populated-LTC.
3. DC-bus capacitor bank sized from §4: bound ΔV during a 60 A pk / 10 ms transient to ≤2–3 V ⇒
   C ≥ I·t/ΔV ≈ 60·0.01/2.5 ≈ 240 µF minimum effective per RO100 joint (plus bulk upstream).
4. Update ADR-0003 status once measured waveforms confirm the option chosen.

## 7. Caveats

- Mass table, COMs, α, speeds, η are project assumptions pending CAD + inverse dynamics (Rev A §10).
- CubeMars peak current/torque duration & duty cycle unconfirmed — request from vendor.
- RI50 winding resistance unknown → its copper-loss/I_dc numbers are lower bounds.
- Not a safety-rated design; torque-inhibit path remains independent (ADR-0002).
