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
| 10:1 | 21.60 N·m | 3.32 N·m | 83 % | 100 rpm | 16.6 A pk | ~1.4 A |
| **12:1** | **21.65 N·m** | **2.78 N·m** | **69 %** | **120 rpm** | **13.9 A pk** | **~1.2 A** |
| 16:1 | 21.78 N·m | 2.09 N·m | 52 % | 160 rpm | 10.5 A pk | ~1.0 A |
| 20:1 | 21.94 N·m | 1.69 N·m | 42 % | 200 rpm | 8.4 A pk | ~0.9 A |
| 24:1 | 22.14 N·m | 1.42 N·m | 36 % | 240 rpm | 7.1 A pk | ~0.9 A |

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
| Worst-case stall/L-R transient | I_sc = 48 V/(1.5·R_ph) ≈ **447 A** (R_ph = 71.5 mΩ) — hardware OCP must trip < 65 A in µs | similar ratio | KVL at zero speed; L=68.5 µH/phase → τ_e≈1 ms |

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

## 5. Selected eFuse configuration: **2 × TPS16851 in parallel per RO100 branch** (fixes ADR-0003 ↔ ADR-0005)

Design decision (Rev B.1): the TPS16851 is a **20 A-class device** (TI's standalone eFuse portfolio
tops out there — no 40 A+ single package exists), while the CubeMars DC envelope per RO100 joint is
**20 A continuous / 62 A short-duty**. One device cannot pass either point with margin, so each
RO100 branch (J1, J2) uses **two TPS16851 in TI's documented primary/secondary parallel mode**.
Rejected alternatives: single device at ILIM > 20 A (exceeds absolute rating); a higher-current
single eFuse (part does not exist — earlier "TPS16690" reference was erroneous); discrete
hot-swap controller + external FETs (viable fallback, but adds a design cycle we avoid by paralleling).

**Per-branch sizing targets (computed in `joint_loads_revB.py`, section "[eFuse]"):**

| Parameter | Value | Basis |
|---|---|---|
| Branch continuous | 20 A → **10 A/device nominal** | RO100 rated DC ÷ 2 channels |
| Branch peak (short duty) | 62 A → **≈31 A/device** | RO100 peak DC ÷ 2 — must be inside device transient SOA curve at t_peak; **confirm duration/duty with CubeMars + TI SOA graph** |
| **ILIM per device** | **12 A → 24 A branch limit** | 20 A rated + ~20 % margin; set via per-device RTN (parallel mode still programs per-channel limits — verify against datasheet wiring for shared vs independent ILIM pins) |
| ITIMER | from measured cap-inrush | bus cap bank (§6.3) charges through the branch at turn-on; time delay so inrush doesn't nuisance-trip |
| Ballast LR per channel | ~10 mΩ (or matched copper) | share-mismatch defense: ΔVds = I·ΔRds(on) spread drives circulating error; ballast drop ≈ 0.1 V @ 10 A/dev (~0.2 % of V_bus), loss ≈ 1 W/dev @ 10 A |
| Worst-case share error | ≈ ±6 % (≈ ±0.6 A/dev @ 20 A branch) | with ΔRds(on) spread ≤ 30 %; keep high-side dev < 20 A rating — validate with measured IMON of both channels |

**Layout/fault requirements for the parallel pair:**
- Kelvin-connected, symmetric source→load routing per channel; identical copper length/width so
  R_channel mismatch ≪ ballast value; place both thermal pads on one pour with vias per datasheet.
- Wire both nFAULT outputs to the same MCU/monitor net (either trip kills the branch).
- **Asymmetric-fault rule:** if one device desat/trips and the other remains on, the survivor sees
  up to the full branch fault current — the drive's µs hardware OCP (§3) and firmware I_q clamp
  remain the first line of defense; do not rely on the second eFuse alone.
- Common-mode note: during a 60 A pk *phase* transient the DC-lead current is still only a few
  amps (§4) — the 62 A figure is the motor's own stall/L-R DC rating, which the parallel pair now
  covers without forcing a nonexistent 60 A single device.

**Unchanged:** RI50 branches (J3–J6) stay single TPS16851 at ILIM ≈ 3–5 A.
**Voltage note unchanged:** TPS1685x abs max ≈ 60 V vs 48 V bus + regen pump-up — define the bus
clamp (brake resistor / TVS / active clamp) and confirm worst-case V_bus (cold battery, regen into
stiff supply) < rating at all temperatures.

## 6. What this unblocks in the PCB (WIP sheets)

1. `DRIVER.kicad_sch`: pick 80 V / ≥70 A pulsed MOSFET pair, 0.5–1 mΩ shunts (or inline sense) for
   ±70 A, gate driver with hardwired INH/torque-inhibit per ADR-0002, comparator OCP threshold =
   65 A pk mapped to shunt.
2. `EFUSE.kicad_sch`: J1/J2 branches = 2 × TPS16851 in primary/secondary parallel (§5), per-device
   ILIM 12 A via tunable RTN, timer RC from measured inrush, per-channel IMON test points, both
   nFAULT tied together, ~10 mΩ ballast (or matched copper) per channel. J3–J6 stay single devices
   at ILIM 3–5 A. Total device count on the board: 2×2 + 4×1 = **8 TPS16851**.
3. DC-bus capacitor bank sized from §4: bound ΔV during a 60 A pk / 10 ms transient to ≤2–3 V ⇒
   C ≥ I·t/ΔV ≈ 60·0.01/2.5 ≈ 240 µF minimum effective per RO100 joint (plus bulk upstream).
4. Update ADR-0003 status to record the selected configuration: 2 × TPS16851 parallel on RO100
   branches (supersedes the single-device/parallel ambiguity vs ADR-0005); keep the measured-
   waveform validation (Addendum A6 item 7) as the release gate for ILIM/ITIMER values.

## 7. Caveats

- Mass table, COMs, α, speeds, η are project assumptions pending CAD + inverse dynamics (Rev A §10).
- CubeMars peak current/torque duration & duty cycle unconfirmed — request from vendor.
- RI50 winding resistance unknown → its copper-loss/I_dc numbers are lower bounds.
- Not a safety-rated design; torque-inhibit path remains independent (ADR-0002).
