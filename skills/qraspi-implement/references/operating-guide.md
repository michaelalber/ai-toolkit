# QRASPI Implement — Operating Guide

## Implementation Nuances
This skill grows a walking skeleton. Unlike brownfield implementation, every change must be validated against the skeleton's fitness gates.

## Error Recovery
- **Gate Failure**: If a fitness gate trips, the slice is NOT green. Fix the gate failure before proceeding to REFACTOR.
- **Architecture Drift**: If the plan requires a change to the accepted ADRs, STOP and route to `/qraspi-architecture`.

## Session Management
Maintain a fresh session per slice to keep the context budget low. Use the `implementation-log-{slice}.md` as the sole source of truth for resumption.