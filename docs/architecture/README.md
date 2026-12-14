# System architecture

Initial architecture under development.

## Network direction: Single Pair Ethernet

- **Selected network direction:** 10BASE-T1S (IEEE 802.3cg) Single Pair Ethernet.
- Use a shared multidrop single-pair Ethernet segment to connect the six joint controllers and robot-level controller where practical.
- Enable PLCA (Physical Layer Collision Avoidance) for bounded, coordinated access on the half-duplex multidrop segment.
- Use standard Ethernet/IP networking above the PHY: IP addressing, UDP/TCP as appropriate, and a documented robot-control API. The application protocol remains to be selected.
- Provide a gateway/uplink from the robot's 10BASE-T1S segment to ordinary Ethernet for the host computer and AI interface.

**Terminology:** 10BASE-T1S is an Ethernet PHY / link technology, not by itself the robot command protocol or AI interface. It transports ordinary Ethernet frames. The robot API and message schema are separate design decisions.

## Joint controller power and sleep architecture

**Baseline decision:** keep the shared nominal 48 V motor DC bus available during controller sleep; use the onsemi T30HM1TS2500 VBAT/INH wake architecture to switch the local low-voltage electronics.

- Provide a protected, always-on VBAT feed to each T30HM1TS2500. The T30 remains in its low-power sleep state while the joint's switched VCC/VIO and MCU/control rails are off.
- Use the T30 INH output to control the enable input(s) of the external low-voltage regulator(s). INH is a regulator-control signal, not a supply rail for the joint electronics.
- Keep the T30's VBAT domain and the minimum circuitry required for wake detection alive. Do not power external loads from the T30 VDD output; the datasheet says it is not intended to supply external devices or passive loads.
- On wake, restore the switched regulator rails, allow the MAC-PHY and MCU to complete power-up, then establish communications and perform self-checks before accepting motion commands.
- On sleep, first command a controlled stop, verify the arm is in a permitted holding state, engage any required normally-engaged brakes, inhibit torque through the independent hardware path, and only then shut down the low-voltage control rails.
- The T30 wake mechanism is for availability and power management. It is not an emergency-stop, safe-torque-off or other safety function.

The T30HM1TS2500 datasheet describes VBAT operation with a low-power sleep detector, an INH high-side switch to VBAT, and local/bus wake behavior. The exact VBAT range and pin sequencing must be checked against the selected datasheet revision and the final bus voltage. The 48 V bus is a project nominal value, not a permission to connect VBAT without the required branch protection, filtering and transient design.

## Power distribution and torque inhibit

- Shared motor DC bus: nominal 48 V, provisional, remains present during joint-controller sleep.
- **Motor-branch protection:** TI TPS16851AVMAR, one eFuse per motor-controller DC input (six independent branches total).
- Each joint also gets a separately protected always-on T30 VBAT branch.
- Local low-voltage regulators are enabled by the T30 INH output and switched off in Sleep.
- The motor inverter's gate-driver enable / torque-production path is controlled by a separate hardwired safety chain. It must default to torque inhibited during reset, brownout, MCU boot, communications loss and any safety fault.
- Emergency stop, protective stop, fault latch, brake control and energy isolation require a dedicated safety architecture and risk assessment. Do not assume the T30, network, application MCU or a generic gate-driver enable pin is safety-rated.
- Keep the means of removing or isolating motor energy independent of the AI host and normal network traffic. The final design may require a safety-rated contactor or other energy-isolation device, depending on the risk assessment.
- Define how regenerative energy is handled when the motor bus remains energized, and how bus overvoltage is limited during controlled and emergency stops.

**PoDL decision:** do not put PoDL on the shared multidrop T1S pair in the first revision. Use separate power conductors. Treat any power injection over the multidrop data pair as a custom, non-standard development requiring a complete bias/isolation/protection/EMC design; do not assume point-to-point PoDL arrangements apply to a multidrop segment.

## Expected subsystems

- Six modular joint actuators.
- One joint controller per axis (proposed).
- Shared DC power distribution.
- Six independent TPS16851AVMAR motor-controller input eFuse branches.
- Always-on VBAT and T30 wake domain per joint.
- Switched low-voltage control electronics per joint.
- 10BASE-T1S multidrop network with assigned PLCA IDs and a designated coordinator.
- Robot-level motion controller / Ethernet gateway.
- Host computer running the AI application, connected through the Ethernet uplink.
- Independent hardwired safety chain / torque-inhibit and energy-isolation path.
- Tool interface for the Robotiq 2F-85.

## Joint-controller MCU

- **Selected MCU platform:** STM32G4, with STM32G431CBT6 as the initial Rev A candidate.
- Each joint MCU executes local FOC, synchronized current sampling, rotor-feedback processing, local torque/speed control and fast fault handling.
- Keep coordinated trajectory generation at the robot-level controller; do not close phase-current or FOC loops over 10BASE-T1S.
- The T30HM1TS2500 remains a separate SPI-connected 10BASE-T1S MAC-PHY.
- Treat STM32G431CBT6 as a candidate until PWM, ADC trigger/channel, encoder SPI/SSI, T30 SPI/GPIO and remaining I/O allocations are checked against the actual package pinout. See [ADR 0004](../decisions/0004-joint-controller-mcu.md).

## Control partitioning

- Keep current, torque and FOC loops local to each joint controller; do not close motor phase-control loops over the network.
- Keep coordinated trajectory generation and joint-level setpoints in the robot controller.
- Use the network for commands, state, diagnostics, configuration and synchronized motion data.
- Define watchdog timeouts, command freshness, fault propagation and safe-stop behavior independently of the AI application.
- A network wake request may restore electronics, but must not by itself enable the inverter or release a brake.

## Physical-layer design items to validate

- Evaluate the onsemi T30HM1TS2500 as the SPI MAC-PHY for each joint controller; confirm its TC6 driver, host MCU support, PLCA configuration and wake-up sequence.
- Confirm the intended multidrop node count, cable/PCB topology, stub lengths, segment length, termination and EMC layout against the selected PHY reference design and IEEE requirements.
- Assign unique PLCA node IDs and configure one coordinator.
- Determine whether IEEE 802.1AS time synchronization is needed for coordinated motion.
- Confirm throughput and worst-case latency with the expected number of nodes and message rates.
- Validate the exact T30 VBAT/VCC/VIO sequencing, INH loading, wake configuration, sleep current and reset behavior on hardware.

Do not treat this document as a frozen interface specification; detailed network, power and application-layer choices remain open.
