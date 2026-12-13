# QRSPI Implement Operating Guide

## AI Discipline (WRONG/RIGHT)
- **WRONG:** Fixing the baseline before starting $\rightarrow$ **RIGHT:** Reporting the baseline failure and stopping.
- **WRONG:** Writing code then adding a test $\rightarrow$ **RIGHT:** Writing a failing test, recording the failure, then writing the minimal code to pass.
- **WRONG:** Silently changing the design during implementation $\rightarrow$ **RIGHT:** Recording the discovery, amending the spec, and obtaining human approval.
- **WRONG:** Combining multiple slices into one session $\rightarrow$ **RIGHT:** Checkpointing after every slice to prevent context bloat and preserve the resumption point.

## Error Recovery
- **Test passes on RED step:** The test is either too weak or the behavior already exists. Fix the test or update the plan.
- **Build fails on GREEN step:** The implementation is incomplete or broken. Refactor or fix the code until the build is green.
- **Discovery of a new trust boundary:** STOP immediately. Route to `/qrspi-spec` to evaluate security mitigations before proceeding.
- **Context limit reached:** Checkpoint to the current slice log and tell the user to start a fresh session.
