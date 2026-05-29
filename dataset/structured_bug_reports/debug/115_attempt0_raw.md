### Summary
Icarus Verilog’s BLIF backend crashes with an assertion failure when synthesizing a case statement that has only a single branch.

### Description
1. Observed Behavior: Compiling with the BLIF target (-tblif) triggers an assertion failure “failed assertion sel_need >= 2” in synth2.cc, causing the compiler to abort.
2. Verilog Feature: A combinational always block containing a case statement with only one case item (no default).
3. Phase Analysis: RTL Optimization / Synthesis phase (BLIF backend generation), not parsing or elaboration.

### Testcase (Verilog)
```verilog
module top;
  reg state;
  reg next_state;

  always @* begin
    next_state = 1'b0;
    case (state)
      1'b0: next_state = state;
    endcase
  end
endmodule
```

### Affected_Files (C/C++)
["synth2.cc"]