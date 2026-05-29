### Summary
Verilator crashes with an internal error when compiling SystemVerilog code that uses the "split_var" Verilator-specific attribute.

### Description
1. Observed Behavior: Running Verilator with --lint-only on the provided SystemVerilog file results in an internal fault, terminating with "%Error: Verilator internal fault, sorry. Suggest trying --debug --gdbbt" and "%Error: Command Failed verilator_bin --lint-only foo.sv".
2. Verilog Feature: Use of the Verilator-specific "split_var" attribute applied to a variable declaration.
3. Phase Analysis: The failure most likely occurs during the Elaboration/RTL Optimization phase, where Verilator processes attributes and performs variable splitting transformations, rather than during parsing or runtime execution.

### Testcase (Verilog)
```verilog
module top;
    /*verilator split_var*/ logic [7:0] a;
endmodule
```

### Affected_Files (C/C++)
[]