# ADR 0004: Joint-controller MCU selection

- **Status:** Accepted for the Rev A design direction; exact device/package and pinout remain subject to peripheral-allocation review.
- **Date:** 2026-12-14

## Context

Each ARM-500 joint controller must execute its motor-control loop locally. The controller needs deterministic PWM generation, synchronized current acquisition, rotor-position feedback, fault handling and communication with the robot-level controller over the selected 10BASE-T1S network.

The MCU choice is between a general-purpose wireless/network-oriented MCU such as the ESP32 family and a motor-control-oriented MCU.

## Decision

Select the **STMicroelectronics STM32G4 family** as the joint-controller MCU platform. Use the **STM32G431CBT6** as the initial Rev A candidate.

The STM32G431 provides a Cortex-M4F core up to 170 MHz, advanced motor-control timers with complementary PWM/dead-time and emergency-stop capability, two fast ADCs, comparators, operational amplifiers, CORDIC and FMAC accelerators. These peripherals align well with a local FOC implementation and synchronized current sampling.

The ESP32 is not selected as the primary per-joint FOC MCU. It may still be used elsewhere as a robot-level gateway or application processor if a separate need justifies it; it is not part of the selected joint-controller baseline.

## Control partition

The STM32 on each joint controller is responsible for:
- Local motor FOC and SVPWM generation.
- Synchronized phase-current acquisition and current-loop execution.
- Rotor feedback acquisition and electrical-angle calculation.
- Local speed/torque control and command limiting.
- Motor, inverter and board temperature monitoring.
- Fast fault response, watchdog handling and local fault latching.
- Brake sequencing/interlocks as commanded by the system safety architecture.
- Exchanging setpoints, status and diagnostics over the T30-based 10BASE-T1S interface.

The robot-level controller remains responsible for coordinated trajectories and multi-axis motion. Do not close phase-current or FOC loops over the network.

The MCU, application firmware and network interface are not a safety-rated torque-disable function. Hardware gate-driver inhibit and the independent safety chain remain separate requirements.

## Device-selection caveat

STM32G431CBT6 is a starting candidate, not a completed pin-level design. Before freezing the exact order code, verify:
1. PWM timer complementary outputs, dead-time and break/fault input allocation for the selected gate driver.
2. ADC channel availability, simultaneous sampling requirements, trigger routing and current-sense amplifier connections.
3. SPI/SSI pin allocation and timing for the selected rotor encoder.
4. SPI and GPIO requirements for the onsemi T30HM1TS2500 MAC-PHY.
5. Debug, programming, brake, temperature, voltage-monitor and expansion I/O requirements.
6. Flash/RAM headroom and firmware architecture.

If the G431CBT6 package or resource allocation proves too restrictive, evaluate a larger STM32G4 device/package before considering a different MCU architecture. The STM32G474 is a reasonable higher-resource family candidate.

## Consequences

- The joint controller is based on a deterministic motor-control MCU rather than relying on a general-purpose application MCU for FOC.
- FOC and fast fault response remain local to each actuator.
- The selected MCU has no native 10BASE-T1S MAC-PHY interface; the T30 remains a separate SPI-connected network device.
- Exact MCU package, pin mapping, ADC topology, PWM mapping and firmware implementation remain open engineering tasks.
- This decision does not establish a safety certification or validate the complete motor-control design.

## References

- STMicroelectronics, [STM32G431 datasheet](https://www.st.com/resource/en/datasheet/stm32g431cb.pdf).
- STMicroelectronics, [STM32G4 product family](https://www.st.com/en/microcontrollers-microprocessors/stm32g4-series/products.html).
