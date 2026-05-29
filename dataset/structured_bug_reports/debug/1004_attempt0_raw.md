### Summary
Icarus Verilog incorrectly emits a warning about for-loop index usage in always_comb when the loop bound is a localparam defined by an arithmetic expression.

### Description
1. Observed Behavior: When a localparam used as the upper bound of a for loop in an always_comb block is defined using an arithmetic expression (e.g., localparam FOO = 3 + 1), Icarus Verilog emits the warning: "A for statement must use the index (i) in the condition expression to be synthesized in an always_comb process." This warning is spurious because the loop condition does use the index (i < FOO). The warning does not occur when the localparam is a simple constant (e.g., localparam FOO = 3).

2. Verilog Feature: SystemVerilog localparam/parameter arithmetic expressions, for-loop in always_comb, and unpacked array declarations sized by parameters.

3. Phase Analysis: Elaboration. The issue arises during compile-time static analysis of always_comb constructs and for-loop conditions after parameter evaluation/constant folding, not at parsing or runtime execution.

### Testcase (Verilog)
```verilog
module top;
    localparam FOO = 3 + 1;

    logic v  [0:FOO-1];
    logic nv [0:FOO-1];

    integer i;
    always_comb begin
        for (i = 0; i < FOO; i = i + 1) begin
            nv[i] = 1'b0;
            if (v[i]) nv[i] = 1'b1;
        end
    end
endmodule
```

### Affected_Files (C/C++)
[]