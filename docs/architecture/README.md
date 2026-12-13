# System architecture

Initial architecture under development.

Expected subsystems:
- Six modular joint actuators.
- One joint controller per axis (proposed).
- Shared DC power distribution.
- Robot-level motion controller.
- CAN-FD or another deterministic field bus (to be selected).
- Independent safety chain / hardware disable path.
- Tool interface for the Robotiq 2F-85.

Do not treat this list as a frozen interface specification.
