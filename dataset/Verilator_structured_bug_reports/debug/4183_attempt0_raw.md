### Summary
Release statements incorrectly disrupt combinational and continuous assignments during simulation, causing oscillation instead of tracking the source signal.

### Description
- Observed Behavior: Signals driven by always_comb and a continuous assign (lhs1 and lhs2) oscillate when release is called on them, even though no prior force was applied; they should simply reflect rhs without perturbation.
- Verilog Feature: SystemVerilog force/release semantics applied to variables/nets, interaction with always_comb procedural assignment and continuous assignment.
- Phase Analysis: The issue most likely occurs during VVP Runtime Execution (simulation runtime semantics/scheduling of force/release and driver resolution), not during parsing or elaboration.

### Testcase (Verilog)
```verilog
module top;
  logic clk;
  logic [31:0] lhs1, lhs2, rhs;

  // Combinational and continuous drivers of lhs1/lhs2 from rhs
  always_comb lhs1 = rhs;
  assign lhs2 = rhs;

  // Drive rhs on posedge; release targets on negedge
  always @(posedge clk) rhs = '1;
  always @(negedge clk) begin
    release lhs1;
    release lhs2;
  end

  // Clock generation
  initial begin
    clk = 0;
    forever #1 clk = ~clk;
  end
endmodule
```

### Affected_Files (C/C++)
[]