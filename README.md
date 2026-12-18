# ARM-500

A six-axis, tabletop robotic arm project inspired by collaborative industrial arms.

> **Status:** early concept / feasibility phase. Dimensions, loads, motor sizing, transmission ratios, and control architecture are provisional until validated by calculations, CAD, and bench testing.

## Project goals

- Six revolute axes (J1–J6).
- Nominal shoulder-to-tool-flange reach: 500 mm.
- Payload target: 0.5 kg, excluding the gripper.
- Target repeatability: ±0.5 mm (ambitious; requires validation).
- Target project budget: CAD $1,000–2,000.
- Robotiq 2F-85-compatible tool interface.
- Custom electronics, motor-control PCBs, and firmware.
- Modular joint architecture with common motor/controller hardware where practical.

## Current concept

- Candidate motors: CubeMars RO100 KV55 Standard with Hall and temperature sensors for J1 (base) and J2 (shoulder), pending validation; the earlier RI50 KV100 concept remains the baseline for other axes until separately reviewed.
- RO100 J1/J2 evaluation and preliminary calculations: `docs/calculations/preliminary_mechanical_loads_revA.md` (Addendum A); motor decision: `docs/decisions/0005-ro100-kv55-j1-j2.md`.
- Candidate drive: one custom FOC joint-controller PCB per axis.
- Candidate DC distribution: shared nominal 48 V motor bus, kept available during controller sleep; final voltage and protection design TBD.
- Joint electronics: candidate onsemi T30HM1TS2500 10BASE-T1S MAC-PHY with always-on VBAT wake domain and INH-controlled switched low-voltage regulators.
- Torque production: separate hardwired torque-inhibit / safety path, independent of the T1S network, MCU and AI host.
- Candidate transmissions: custom cycloidal reducers, with ratios varied by joint.
- Position feedback: rotor feedback for FOC plus independent output-side joint encoders.
- Network direction: 10BASE-T1S (IEEE 802.3cg) Single Pair Ethernet, using a multidrop segment and PLCA.
- Host/AI connectivity: Ethernet uplink to a robot controller/gateway; robot command API and message schema TBD.
- J2/J3: evaluate normally-engaged brakes and counterbalance; do not rely on motor holding torque or gearbox friction for safe holding.
- PoDL: not used on the shared multidrop T1S pair in Rev A; separate power conductors are the baseline.

All items above are design candidates, not released specifications.

## Repository map

- `docs/requirements/` — requirements and acceptance criteria.
- `docs/architecture/` — system architecture and interfaces.
- `docs/decisions/` — dated engineering decision records.
- `docs/calculations/` — load cases, kinematics, dynamics, thermal and electrical sizing.
- `mechanical/cad/` — parametric CAD sources and neutral exports.
- `mechanical/transmissions/` — reducer designs and test data.
- `electronics/joint_controller/` — schematics, PCB, BOM and bring-up notes.
- `electronics/power_distribution/` — bus, protection and distribution design.
- `firmware/` — joint and robot firmware.
- `simulation/` — kinematic, dynamic and control simulations.
- `manufacturing/` — drawings, fabrication notes and assembly instructions.
- `test/` — test plans, results and calibration records.

## Engineering rules

1. Label assumptions explicitly; do not silently turn estimates into requirements.
2. Keep calculations and their input assumptions under version control.
3. Record design-changing decisions in `docs/decisions/`.
4. Do not use printed polymer as the sole load path for high-torque joints.
5. Validate gearbox efficiency, backlash, stiffness, thermal limits and bearing loads experimentally.
6. Treat the ±0.5 mm repeatability target as an acceptance objective, not a guaranteed result.
7. Keep safety-critical stopping, overcurrent and bus protection independent of high-level application software.
8. Keep real-time motor-control loops local; do not depend on AI or network availability for motor commutation or safety.

## First engineering milestones

1. Freeze the initial requirements and coordinate conventions.
2. Confirm motor variants, encoder options, and manufacturer interface data.
3. Establish joint torque/speed/thermal design cases from a mass budget.
4. Develop and test one representative joint module before duplicating it.
5. Validate the 10BASE-T1S physical network and select the robot application protocol.
6. Build the arm kinematic model and verify reach, singularities and collision envelopes.
7. Iterate mechanical and electrical designs from measured prototype data.

## License

No license has been selected yet. Do not assume the contents are open for reuse until a license is added.
