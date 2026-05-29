### Summary
Verilator crashes with a SIGSEGV during compilation when processing procedural while loops in always blocks.

### Description
1. Observed Behavior: The Verilator compile run terminates with a segmentation fault (SIGSEGV). Prior to the crash, multiple messages indicate “Unknown node type in SimulateVisitor: WHILE,” suggesting the compiler encounters unsupported AST nodes during a simulation-related transformation.
2. Verilog Feature: Procedural while loops inside always blocks (IEEE 1364-2001).
3. Phase Analysis: RTL Optimization. The crash occurs during Verilator’s internal transformation/optimization passes (e.g., Simulate/Table/Gate), not during runtime execution.

### Testcase (Verilog)
```verilog
module top(input clk);
    reg [3:0] cnt;
    integer i;
    always @(posedge clk) begin
        i = 0;
        while (i < 4) begin
            cnt <= cnt + 1;
            i = i + 1;
        end
    end
endmodule
```

### Affected_Files (C/C++)
["V3Ast.cpp", "V3Table.cpp", "V3Simulate.h", "V3Const.cpp", "V3Dead.cpp", "V3Active.cpp", "V3Split.cpp", "V3SplitAs.cpp", "V3TraceDecl.cpp", "V3Force.cpp", "V3Gate.cpp"]