### Summary
Icarus Verilog ignores specify path delays when the destination net is driven by a conditional (ternary) continuous assignment, resulting in instantaneous signal changes instead of the specified delays.

### Description
1. Observed Behavior: Path delays defined in a specify block are applied correctly for direct assignments (e.g., assign C = A), but are ignored when the destination is driven via a conditional (ternary) operator in a continuous assignment (e.g., assign B = nOE ? ... : dir ? A : ...). As a result, signals propagate with 0 delay instead of the specified delay values, even though other simulators honor these delays.

2. Verilog Feature: The issue involves specify path delays (module path declarations in a specify/endspecify block) interacting with conditional (ternary) operators in continuous assignments, often with tri-state ('z') behavior on inout/tri nets.

3. Phase Analysis: Elaboration — the compilation phase likely fails to attach or translate the specify path delays to the generated netlist for conditional continuous assignments, leading to the runtime ignoring those paths.

### Testcase (Verilog)
```verilog
`timescale 1ns/1ns

module dut(input a, input en, output y);
  specify
    (a *> y) = 10;
  endspecify
  assign y = en ? a : 1'bz;  // Conditional continuous assignment
endmodule

module tb;
  reg a, en;
  wire y;
  dut u(.a(a), .en(en), .y(y));
  integer t;
  initial begin
    en = 1;
    a  = 0;
    #1;
    t = $time;
    a = 1;
    wait (y === 1'b1);
    $display("delta=%0d", $time - t); // Expected >=10ns, observed 0ns
  end
endmodule
```

### Affected_Files (C/C++)
[]