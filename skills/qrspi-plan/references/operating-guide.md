# QRSPI Plan Operating Guide

## AI Discipline (WRONG/RIGHT)
- **WRONG:** Planning a "database phase" $\rightarrow$ **RIGHT:** Planning a "Persistence for User Registration" slice.
- **WRONG:** Using generic paths like "the service layer" $\rightarrow$ **RIGHT:** Using exact paths like `src/services/UserRegistrationService.cs`.
- **WRONG:** Writing implementation code in the plan $\rightarrow$ **RIGHT:** Describing the change and referencing the test that proves it.

## Error Recovery
- **Spec Conflict:** If planning reveals a conflict with the approved spec, STOP and return to `qrspi-spec` to amend the design.
- **Horizontal Slicing:** If the plan drifts toward layers, STOP and re-slice.
- **Light Route Discovery:** If a Light route task proves more complex than expected, recommend a switch to Full route and return to `qrspi-questions`.
