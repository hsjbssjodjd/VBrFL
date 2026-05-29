### Summary
Verilator currently lacks support for initializing a dynamic array using a pattern (array literal) in the dynamic array constructor (new[size](...)), resulting in a compile-time failure.

### Description
1. Observed Behavior: Attempts to allocate and initialize a dynamic array with a pattern inside the new[] constructor fail to compile in Verilator (as seen in failing sv-tests). This is an unimplemented feature rather than a runtime issue.
2. Verilog Feature: SystemVerilog dynamic array allocation with initialization using an assignment pattern (e.g., mema = new[4] ('{8'd1,8'd2,8'd3,8'd4});).
3. Phase Analysis: Elaboration (width/type checking and AST lowering). The parser likely accepts the syntax, but the elaboration/width pass (e.g., V3Width) and AST construction do not handle converting the assignment pattern into an initializer for the dynamic array new[].
4. 

### Testcase (Verilog)
```verilog
module top;
    byte mema[];
    initial begin
        mema = new[4]('{8'd1, 8'd2, 8'd3, 8'd4});
    end
endmodule
```

### Affected_Files (C/C++)
[]