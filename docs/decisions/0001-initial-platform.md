# ADR 0001: Initial platform direction

- **Status:** Proposed
- **Date:** 2026-12-13

## Context

The project is a budget-conscious six-axis tabletop arm with a 500 mm nominal shoulder-to-flange reach and a 0.5 kg payload target excluding the gripper. Custom electronics are a core project capability.

## Decision direction

- Evaluate CubeMars RI-series frameless BLDC motors, initially using RI50 KV100 as the common candidate.
- Develop a reusable custom FOC joint-controller PCB, provisionally one per joint.
- Use motor-side feedback for commutation/control and independent output-side feedback for actual joint position.
- Evaluate custom cycloidal transmissions with joint-specific ratios.
- Evaluate a brake and counterbalance for gravity-loaded axes.

## Consequences and open questions

- The RI motor is a frameless motor kit, not a complete actuator; mechanical rotor/stator mounting, bearings, encoder, drive electronics and thermal path must be designed.
- Motor variant, encoder arrangement, DC bus, current limits, communications, safety architecture and gearbox ratios remain unvalidated.
- The RI50 must pass torque-speed, continuous thermal and holding-torque tests before it is frozen as the standard motor.
