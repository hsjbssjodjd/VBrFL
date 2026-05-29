### Summary
Verilator fails to escape dollar signs in source file names when generating the C++ model and Makefile, leading to build failures.

### Description
1. Observed Behavior: When a Verilog source file name contains a dollar sign ($), Verilator accepts and processes the file, but the generated C++ output and Makefile include the unescaped dollar sign. This causes the subsequent compilation via make to fail because make interprets $ as a variable expansion.
2. Verilog Feature: Handling of Verilog source file names containing special characters (specifically the dollar sign), not a specific language construct.
3. Phase Analysis: Elaboration (code generation and Makefile emission), followed by failure during the external build step.

### Testcase (Verilog)
```verilog
module top;
endmodule
```

### Affected_Files (C/C++)
[]