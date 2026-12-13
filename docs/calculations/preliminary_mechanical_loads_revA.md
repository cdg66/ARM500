# Preliminary mechanical load calculations — Rev A

**Status:** feasibility estimate only; not a released design calculation.  
**Revision:** A  
**Date:** 2026-12-13  
**Units:** SI unless noted.

## 1. Purpose and scope

This note captures the first-order gravity, acceleration, output-torque, bearing-couple and motor-speed estimates used to assess the RI50-based six-axis concept. It is intended to make the assumptions reviewable and to identify what must be measured or calculated before detailed mechanical design.

It is not a substitute for a full multibody dynamic model, finite-element analysis, bearing-life calculation, reducer tooth/contact analysis, or a risk-assessed safety design.

## 2. Design targets and candidate hardware

| Parameter | Preliminary value |
|---|---:|
| Shoulder-to-tool-flange reach | 500 mm |
| Upper-arm nominal length | 230 mm |
| Forearm nominal length | 190 mm |
| Wrist nominal length | 80 mm |
| Payload (excluding gripper) | 0.5 kg |
| Repeatability objective | ±0.5 mm |
| Candidate motor | CubeMars RI50 KV100 |
| RI50 rated torque used for estimate | 0.58 N·m |
| RI50 peak torque (not used as continuous rating) | 1.67 N·m |
| Assumed reducer efficiency | 0.65 |
| Nominal motor bus | 48 V, provisional |

The 0.65 efficiency is a conservative placeholder for early sizing, not a measured efficiency for the proposed custom cycloidal stages. Actual efficiency will vary with ratio, speed, load, lubrication, temperature and manufacturing quality.

## 3. Joint mass and centre-of-mass assumptions

The following are provisional lumped masses and distances from the shoulder axis (J2). Distances are perpendicular lever arms in the horizontal arm pose used for the gravity worst-case estimate.

| Component group | Assumed mass | J2 lever arm |
|---|---:|---:|
| Upper arm structure | 0.80 kg | 0.115 m |
| Elbow actuator / joint hardware | 0.45 kg | 0.230 m |
| Forearm structure | 0.70 kg | 0.325 m |
| Wrist assembly | 1.40 kg | 0.460 m |
| Gripper + adapter + 0.5 kg payload | 1.575 kg | 0.590 m |
| **Total distal/arm mass represented** | **4.925 kg** | — |

The 1.575 kg terminal group assumes 1.075 kg for the gripper and adapter combined, plus the 0.5 kg payload. This is a placeholder and must be replaced by actual selected gripper, adapter, cable and tool masses.

The 1.40 kg wrist assembly is intentionally a system-level estimate. It includes the downstream wrist motors, reducers, bearings, housings and wiring represented by that mass group; it must not be interpreted as the mass of one motor.

## 4. J2 shoulder gravity torque and inertia

For a horizontal arm, the gravity torque estimate is:

\[
\tau_{J2,g}=g\sum_i m_i r_i
\]

Using the table above:

\[
\sum_i m_i r_i =
0.80(0.115)+0.45(0.230)+0.70(0.325)+1.40(0.460)+1.575(0.590)
=1.99625\;\mathrm{kg\,m}
\]

\[
\tau_{J2,g}=9.81(1.99625)=19.58\;\mathrm{N\,m}
\]

A point-mass approximation for the arm's inertia about J2 is:

\[
J_{J2}\approx\sum_i m_i r_i^2
=0.953\;\mathrm{kg\,m^2}
\]

At a provisional angular acceleration of 2 rad/s²:

\[
\tau_{J2,dyn}\approx\tau_{J2,g}+J_{J2}\alpha
=19.58+0.953(2)=21.49\;\mathrm{N\,m}
\]

This is a simple same-direction gravity-plus-acceleration case. It excludes friction, cable forces, gear inertia, structural flexibility, impact, emergency stopping, arm configurations with different centre-of-mass geometry, and uncertainty in mass estimates. It also does not represent a full inverse-dynamics peak torque.

## 5. J3 elbow estimate

The preliminary elbow case gives:

| Quantity | Estimate |
|---|---:|
| Static gravity torque at J3 | 9.37 N·m |
| Lumped inertia about J3 | 0.2845 kg·m² |
| Assumed angular acceleration | 2 rad/s² |
| Acceleration torque | 0.569 N·m |
| Combined gravity + acceleration estimate | 9.94 N·m |

The J3 estimate is also a simplified planar lumped-mass calculation. Recompute it from the final mass/COM table and full kinematic model before selecting the reducer or brake.

## 6. Candidate reducer ratios and idealized output torque

For early comparison, the proposed ratios and estimated continuous output torque are:

\[
\tau_{out}=\tau_{motor,rated}\,i\,\eta
\]

with 0.58 N·m rated motor torque and assumed efficiency \(\eta=0.65\).

| Joint | Candidate ratio | Stage concept | Estimated rated output torque |
|---|---:|---|---:|
| J1 | 16:1 | 4 × 4 | 6.03 N·m |
| J2 | 72:1 | 9 × 8 | 27.14 N·m |
| J3 | 40:1 | 8 × 5 | 15.08 N·m |
| J4 | 9:1 | single stage | 3.39 N·m |
| J5 | 16:1 | 4 × 4 | 6.03 N·m |
| J6 | 9:1 | single stage | 3.39 N·m |

These are arithmetic estimates, not validated reducer ratings. They assume the motor can continuously deliver its stated rated torque at the required speed and temperature. That operating point must be checked against the manufacturer's torque-speed and thermal curves and verified on a test stand.

For J2, the nominal 27.14 N·m estimate is about 1.26 times the simplified 21.49 N·m gravity-plus-acceleration estimate (about 26% torque headroom relative to the estimated demand). This is not a comfortable design margin once friction, uncertainty, transient loads, thermal derating and safety factors are included. J2 should therefore be treated as a high-risk sizing item. Counterbalance or spring assistance, lower acceleration, lower distal mass, a larger motor, or a higher-capacity transmission may be needed.

For J3, the 15.08 N·m estimate is about 1.52 times the simplified 9.94 N·m estimate. This also needs validation against the full motion envelope and reducer thermal limits.

Peak motor torque must not be used as a continuous rating. A motor's peak torque can only be used for a specified duration and duty cycle, with thermal and drive-current limits respected.

## 7. Output bearing couple — preliminary check

A first-order bearing reaction couple can be estimated by supporting an output moment with two radial reaction forces separated by distance \(L\):

\[
F\approx\frac{M}{L}
\]

For the J2 estimated dynamic moment of 21.49 N·m and an assumed bearing-centre spacing of 42 mm:

\[
F\approx\frac{21.49}{0.042}=512\;\mathrm{N}
\]

The candidate envelope previously considered was a pair of 6004 deep-groove bearings (20 mm bore, 42 mm outside diameter, 12 mm width) on a 20 mm steel output shaft, with 42 mm centre spacing.

The 512 N value is the approximate reaction in the bearing couple due to the applied moment alone. It is not the complete bearing load. Actual bearing selection must include radial and axial external forces, gear mesh forces, shaft overhang, preload/clearance, fits, misalignment, housing compliance, shock loads, lubrication, speed and required L10 life. The bearing pair and carrier stiffness need a separate calculation and physical validation.

## 8. Motor speed checks

For an output angular velocity \(\omega_{out}\), motor speed is approximately \(n_m=i\,n_{out}\). The following are illustrative candidate joint speeds:

| Joint | Assumed output speed | Ratio | Motor speed |
|---|---:|---:|---:|
| J1 | 90°/s | 16:1 | 240 rpm |
| J2 | 60°/s | 72:1 | 720 rpm |
| J3 | 90°/s | 40:1 | 600 rpm |
| J4 | 180°/s | 9:1 | 270 rpm |
| J5 | 120°/s | 16:1 | 320 rpm |
| J6 | 180°/s | 9:1 | 270 rpm |

These speeds appear modest relative to the RI50's advertised speed capability, but the actual motor torque available at each speed, voltage, current and winding temperature must be confirmed from manufacturer curves. Gearbox losses and bearing/seal drag will also matter.

## 9. Safety and holding implications

- J2 and J3 must not rely on motor stall torque, reducer friction or software position control to hold a gravity-loaded arm when power is removed.
- Evaluate normally-engaged brakes sized for the worst-case gravity moment, with suitable margin and a defined engagement/release sequence.
- The 48 V motor bus may remain energized during low-power controller sleep, but torque production must be inhibited by a separate hardwired safety path.
- The safety path must directly inhibit the gate-driver power stage and/or disconnect motor energy as determined by the risk assessment. A network command, MCU output or T30 wake state is not a safety function.
- Do not describe the design as safety-rated until the architecture, components, diagnostics, fault response and validation meet the applicable machinery/robot safety requirements.

## 10. Required next work

1. Replace lumped masses and COM distances with measured CAD mass properties for each link, actuator, reducer, bearing carrier, cable bundle, tool adapter and gripper.
2. Confirm the actual Robotiq 2F-85 mass and selected mounting adapter.
3. Build a complete 6-DOF kinematic and inverse-dynamics model; evaluate gravity and acceleration over the reachable workspace, including worst-case payload orientations.
4. Add gear inertia, motor rotor inertia, reducer efficiency maps, friction and cable/hose forces.
5. Calculate reducer tooth/pin contact stress, disc fatigue, shaft bending/torsion, key/spline or clamp interface stresses, and housing stiffness.
6. Calculate bearing combined loads and L10 life with the actual bearing manufacturer data and fits.
7. Perform FEA on the link and joint housings, then correlate with deflection measurements.
8. Test a representative actuator for torque, backlash, stiffness, efficiency and thermal rise.
9. Revisit the ±0.5 mm repeatability objective after stiffness, backlash and calibration error budgets are available.

## 11. References and provenance

- RI50 KV100 motor ratings are preliminary candidate values taken from the CubeMars product information discussed during concept sizing; obtain the exact motor variant datasheet and torque-speed/thermal curves before design release.
- Link masses, COM locations, reducer ratios, efficiency and joint speeds in this note are project assumptions, not manufacturer specifications.
- Bearing dimensions are standard 6004 envelope dimensions; this note does not establish suitability or life.
