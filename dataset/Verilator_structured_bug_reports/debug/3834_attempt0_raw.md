### Summary
Verilator leaks AST VARREF nodes during the V3Sched scheduling pass in the __VactTriggered function, causing tests to fail under VL_LEAK_CHECKS.

### Description
1. Observed Behavior: When running with VL_LEAK_CHECKS enabled, multiple tests (e.g., t/t_EXAMPLE.pl) fail with an error indicating a leaked AST node: “%Error: LeakedNode: VARREF … __VactTriggered.” The leak is traced to a VARREF created via cloning in V3Sched.cpp:1156: `AstCFunc* const dumpp = actTrig.m_dumpp->cloneTree(false);`. The leak report originates from V3Ast.cpp:1123 during leak dump.
2. Verilog Feature: Scheduling of procedural blocks with event controls (e.g., always @(posedge clk)), which triggers generation of __VactTriggered scheduling logic.
3. Phase Analysis: RTL Optimization (specifically the V3Sched scheduling pass within the compiler’s middle-end optimization/elaboration phase).

### Testcase (Verilog)
```verilog
module top(input clk, input in, output reg out);
    always @(posedge clk) begin
        out <= in;
    end
endmodule
```

### Affected_Files (C/C++)
["V3Ast.cpp", "V3Sched.cpp"]