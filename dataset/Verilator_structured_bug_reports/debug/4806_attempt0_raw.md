### Summary
Top-level module timeunit incorrectly overrides child module’s timeunit, leading to wrong delay scaling and $realtime values during simulation.

### Description
1. Observed Behavior:
   - When the top module and a child module declare different timeunit/timeprecision, the child module’s delays behave as if the top module’s timeunit were applied.
   - This causes real-number delays (e.g., #(500e-9)) in the child to be scheduled far earlier than expected, and $realtime in the child reports times orders of magnitude smaller (e.g., femtoseconds instead of microseconds).
   - With matching timeunits (both 1s), the timing is correct; with top=1ns and child=1s, the child completes too quickly. The reporter suspects primarily # delays are affected.

2. Verilog Feature:
   - SystemVerilog timeunit/timeprecision declarations and their hierarchical scoping.
   - Real-number delays (#(<real>)) and $realtime time reporting within modules.

3. Phase Analysis:
   - Elaboration: The bug most likely arises during elaboration where per-module timeunit/timeprecision should be bound and used to scale delays; the implementation appears to apply the parent’s timeunit to child delay calculations.

### Testcase (Verilog)
```verilog
module top;
  timeunit 1ns;  // Parent timeunit differs from child
  timeprecision 1ps;
  bot u();
endmodule

module bot;
  timeunit 1s;   // Child's own timeunit should apply here
  timeprecision 1fs;

  real delay;

  initial begin
    delay = 500e-9;  // 500 ns
    $display("before: t=%g", $realtime());
    #(delay) $display("after:  t=%g", $realtime());
    $finish;
  end
endmodule
```

### Affected_Files (C/C++)
[]