### Summary
Icarus Verilog crashes with an internal assertion failure due to a vector width mismatch when handling an input vector containing an 'X' bit.

### Description
1. Observed Behavior: The simulator aborts with an assertion failure in vvp_net_sig.cc: “Internal error: Input vector expected width=7, got bit=1'bX, base=0, vwid=6” followed by “Assertion failed: (bits4_.size() == vwid), function filter_vec4, line 900.”
2. Verilog Feature: Vector concatenation that mixes a 1-bit 'X' value with a multi-bit vector to drive a 7-bit signal.
3. Phase Analysis: VVP Runtime Execution (the failure occurs in the vvp backend during signal value handling, not during parsing or elaboration).

### Testcase (Verilog)
```verilog
module top;
    wire [5:0] b = 6'b000000;
    wire [6:0] a;
    assign a = {1'bx, b};
endmodule
```

### Affected_Files (C/C++)
["vvp_net_sig.cc"]