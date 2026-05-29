### Summary
Declaring a SystemVerilog default clocking block causes Verilator to later emit a syntax error in subsequent code that should parse correctly.

### Description
1. Observed Behavior: After introducing a default clocking block, Verilator 5.009 reports a syntax error in following declarations (e.g., a function), despite the SystemVerilog code being valid. No crash is reported; the issue manifests as a parse-time syntax error.
2. Verilog Feature: SystemVerilog default clocking block with a named clocking block and labeled endclocking (default clocking dcb @(posedge clk); endclocking : dcb), followed by a function declaration.
3. Phase Analysis: Parsing.

### Testcase (Verilog)
```verilog
module m;
  bit clk;

  default clocking dcb @(posedge clk);
  endclocking : dcb

  function void build();
  endfunction : build

endmodule : m
```

### Affected_Files (C/C++)
[]