### Summary
Icarus Verilog simulates multi-stage tranif0/tranif1 switch networks with delayed/incorrect signal propagation, producing wrong initial and step-lagged outputs.

### Description
1. Observed Behavior: In a network formed by chained tranif0/tranif1 switch primitives, the output does not resolve at time 0 and appears as X, and on subsequent input changes the output appears to lag by one step (showing the previous cycle’s expected value). For example, with a chained NOR-then-invert network implementing OR(a,b), the expected Y at t=0 is 0, but the simulator reports X; at t=10 with inputs (0,1), expected Y is 1, but the simulator reports 0. Later steps catch up and match. This suggests missing or insufficient zero-delay iterative resolution across multiple switch stages.
2. Verilog Feature: Switch-level primitives tranif0 and tranif1 (bidirectional transmission gates), using supply0/supply1 and multi-stage switch networks.
3. Phase Analysis: VVP Runtime Execution. The issue is due to event scheduling/propagation across switch primitives at runtime (delta-cycle resolution), not parsing, elaboration, or RTL optimization.

### Testcase (Verilog)
```verilog
module top;
  reg a, b;
  wire y;

  supply1 vdd;
  supply0 vss;

  wire w1, w2;

  // NOR stage
  tranif0 (w1, vdd, a);
  tranif0 (w2, w1,  b);
  tranif1 (w2, vss, a);
  tranif1 (w2, vss, b);

  // Invert to get OR
  tranif0 (y, vdd, w2);
  tranif1 (y, vss, w2);

  initial begin
    $monitor("%0t a=%b b=%b Y=%b", $time, a, b, y);
    a = 0; b = 0;
    #10 a = 0; b = 1;
    #10 a = 1; b = 0;
    #10 a = 1; b = 1;
    #10 $finish;
  end
endmodule
```

### Affected_Files (C/C++)
[]