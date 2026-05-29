### Summary
Verilator incorrectly treats SystemVerilog chandle as a 64-bit integer and null as a 1-bit zero, causing width/type mismatches and rejection of valid chandle–null operations.

### Description
- Observed Behavior: Assigning null to a chandle and comparing a chandle to null produce width mismatch warnings (treated as fatal), and using a chandle in an assert condition is rejected because Verilator expects a 1-bit property. The tool reports warnings such as “Operator ASSIGN expects 64 bits… RHS’s CONST '1'h0' generates 1 bits” and exits due to warnings.
- Verilog Feature: SystemVerilog chandle handle type and the null literal, including assignment, equality/inequality checks with null, and use in boolean contexts (assert).
- Phase Analysis: Elaboration (semantic/type checking). The code parses successfully, but the type/width checks during elaboration raise warnings/errors before simulation.

### Testcase (Verilog)
```verilog
module top;
  chandle x;
  initial begin
    x = null;
    assert(x == null);
    assert(x);
  end
endmodule
```

### Affected_Files (C/C++)
[]