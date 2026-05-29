### Summary
Icarus Verilog VPI callbacks cbReadWriteSynch and cbReadOnlySynch ignore the provided s_vpi_time delay when (re)registered, causing callbacks to fire at the current timestep instead of the requested future time.

### Description
- Observed Behavior:
  - When registering VPI callbacks with an s_vpi_time delay value, Icarus Verilog only honors the delay for the first registration of cbReadWriteSynch and cbReadOnlySynch. Subsequent registrations (e.g., performed from within a cbAfterDelay handler) cause these callbacks to trigger at the current simulation time slot, ignoring the provided delay (e.g., expected at times 11 and 19, but occur at 10).
  - ModelSim schedules cbReadWriteSynch and cbReadOnlySynch at the specified future times (e.g., 1 and 9 after start, then 11 and 19, etc.), indicating Icarus’s behavior is inconsistent with other simulators.

- Verilog Feature:
  - VPI callback scheduling semantics involving s_vpi_time and the callback types:
    - cbAfterDelay
    - cbReadWriteSynch
    - cbReadOnlySynch

- Phase Analysis:
  - VVP Runtime Execution (VPI callback scheduling/queueing at runtime). The issue is not in parsing or elaboration but in how the simulator schedules VPI callbacks during simulation.

### Testcase (Verilog)
```verilog
`timescale 1ns/1ns
module top;
  initial begin
    #50 $finish;
  end
endmodule
```

### Affected_Files (C/C++)
[]