### Summary
Verilator crashes with an internal error during compilation, reporting “Canonical variable should be kept or have module refs” at a module instantiation line.

### Description
1. Observed Behavior: Verilator emits an internal error and aborts the build with the message “Canonical variable should be kept or have module refs,” pointing to V3DfgPasses.cpp:329 and a SystemVerilog source line where a module is instantiated.
2. Verilog Feature: SystemVerilog module instantiation (instance of a module, with the instance name identical to the module name in the reported line).
3. Phase Analysis: RTL Optimization (mid-end data-flow graph optimization in V3DfgPasses), after parsing and elaboration.

### Testcase (Verilog)
```verilog
module application_top(input logic clk, input logic [7:0] in, output logic [7:0] out);
    assign out = in;
endmodule

module oscope_top;
    logic clk;
    logic [7:0] a, b;

    // The instance name matches the module name, as in the reported line.
    application_top application_top(
        .clk(clk),
        .in(a),
        .out(b)
    );
endmodule
```

### Affected_Files (C/C++)
["V3DfgPasses.cpp"]