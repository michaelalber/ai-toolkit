# QRASPI Plan — Operating Guide

## Planning Nuances
Greenfield planning is about maintaining the gap between Architecture and Implementation. The plan is a mechanical contract; it should not contain "how" (the implementation logic) but "what" (the exact file and the test to prove it).

## Error Recovery
- **Verticality Failure**: If a slice is found to be horizontal (e.g., "Add all DB tables"), STOP and re-slice immediately.
- **Architecture Conflict**: If planning reveals a flaw in the accepted ADRs, STOP and route to `/qraspi-architecture`.

## Session Management
Plan the next backlog slice in a fresh session. Use the `skeleton.md` backlog as the source of truth for the next target.