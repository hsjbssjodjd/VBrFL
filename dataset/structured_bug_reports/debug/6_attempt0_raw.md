### Summary
vvp crashes with an assertion failure when reducing a unary OR of an arithmetic negation on a 1-bit vector.

### Description
1. Observed Behavior: The simulation (vvp) aborts with an internal assertion failure indicating a vector width mismatch: “Input vector expected width=1, got bit=2'b00, base=0, vwid=2” and an assertion in vvp_net_sig.cc:896 (`bits4_.size() == vwid`).
2. Verilog Feature: Unary reduction OR operator (`|`) applied to the result of a unary arithmetic negation (`-`) on a 1-bit vector (`[0:0]`).
3. Phase Analysis: VVP Runtime Execution (compilation/elaboration succeeds in ivl; the crash occurs during vvp execution).

### Testcase (Verilog)
```verilog
module top(input [0:0] a, output [0:0] y);
  assign y = |(-a);
endmodule
```

### Affected_Files (C/C++)
["vvp_net_sig.cc"]