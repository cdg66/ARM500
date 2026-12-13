# System architecture

Initial architecture under development.

## Network direction: Single Pair Ethernet

- **Selected network direction:** 10BASE-T1S (IEEE 802.3cg) Single Pair Ethernet.
- Use a shared multidrop single-pair Ethernet segment to connect the six joint controllers and robot-level controller where practical.
- Enable PLCA (Physical Layer Collision Avoidance) for bounded, coordinated access on the half-duplex multidrop segment.
- Use standard Ethernet/IP networking above the PHY: IP addressing, UDP/TCP as appropriate, and a documented robot-control API. The application protocol remains to be selected.
- Provide a gateway/uplink from the robot's 10BASE-T1S segment to ordinary Ethernet for the host computer and AI interface.

**Terminology:** 10BASE-T1S is an Ethernet PHY / link technology, not by itself the robot command protocol or AI interface. It transports ordinary Ethernet frames. The robot API and message schema are separate design decisions.

## Expected subsystems

- Six modular joint actuators.
- One joint controller per axis (proposed).
- Shared DC power distribution.
- 10BASE-T1S multidrop network with assigned PLCA IDs and a designated coordinator.
- Robot-level motion controller / Ethernet gateway.
- Host computer running the AI application, connected through the Ethernet uplink.
- Independent safety chain / hardware disable path.
- Tool interface for the Robotiq 2F-85.

## Control partitioning

- Keep current, torque and FOC loops local to each joint controller; do not close motor phase-control loops over the network.
- Keep coordinated trajectory generation and joint-level setpoints in the robot controller.
- Use the network for commands, state, diagnostics, configuration and synchronized motion data.
- Define watchdog timeouts, command freshness, fault propagation and safe-stop behavior independently of the AI application.

## Physical-layer design items to validate

- Select a 10BASE-T1S PHY or MAC-PHY compatible with the chosen MCU and host interface.
- Confirm the intended multidrop node count, cable/PCB topology, stub lengths, segment length, termination and EMC layout against the selected PHY reference design and IEEE requirements.
- Assign unique PLCA node IDs and configure one coordinator.
- Determine whether IEEE 802.1AS time synchronization is needed for coordinated motion.
- Confirm throughput and worst-case latency with the expected number of nodes and message rates.

Do not treat this document as a frozen interface specification; detailed network and application-layer choices remain open.
