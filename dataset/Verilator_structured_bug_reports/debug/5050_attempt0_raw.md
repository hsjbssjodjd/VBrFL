### Summary
Verilator v5.024 crashes with an internal error during compilation when inlining a local constant routed through a submodule’s output.

### Description
1. Observed Behavior: The compiler aborts with “Internal Error: Variable inlining should make this impossible” pointing to V3DfgPasses.cpp:314, with the source location at t/t_module_output_error.v:3:10.
2. Verilog Feature: SystemVerilog local variable initialized to a constant (logic one = '1) passed into a submodule input, with the submodule connecting that input to its output via a continuous assignment and the parent module exporting that output.
3. Phase Analysis: RTL Optimization (dataflow/inlining pass), specifically within Verilator’s V3DfgPasses variable inlining stage; not a parsing or runtime issue.

### Testcase (Verilog)
```verilog
module t_module_output_error_2(input in, output out);
    assign out = in;
endmodule

module t_module_output_error(input clk, output out);
    logic one = '1;
    t_module_output_error_2 dut_inst(.in(one), .out(out));
endmodule
```

### Affected_Files (C/C++)
["V3DfgPasses.cpp"]