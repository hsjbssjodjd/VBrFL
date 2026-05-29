### Summary
Verilator crashes with a core dump when compiling designs using ibex_core_tracing, triggered by enabling a nonzero -comp-limit-blocks option.

### Description
- Observed Behavior: Verilator consistently crashes (core dump/segmentation fault) during compilation when the -comp-limit-blocks option is set to a nonzero value. The issue reproduces across versions 4.214, 5.002, 5.006, and 5.008 on Ubuntu 18.04 and Windows 10, and is independent of the selected C++ compiler (MSVC or Clang). The reporter suspects an AST visitation bug where an AstJmpLabel node is freed too early.
- Verilog Feature: SystemVerilog control-flow within procedural blocks (loops containing break/continue or equivalent named block disable), typical of ibex_core_tracing.
- Phase Analysis: RTL Optimization (AST transformation/visitation during compile-time), not Parsing or Elaboration, and not runtime execution.

### Testcase (Verilog)
```verilog
module top(input logic clk);
    logic [7:0] sum;
    int i;
    always_ff @(posedge clk) begin : blk
        sum <= 0;
        for (i = 0; i < 16; i++) begin
            if (i == 3) continue;
            if (i == 7) break;
            sum <= sum + i;
        end
    end
endmodule
```

### Affected_Files (C/C++)
[]