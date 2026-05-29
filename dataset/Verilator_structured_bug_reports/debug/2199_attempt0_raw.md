### Summary
Compiling a SystemVerilog unique case statement using “case … inside” with --assert fails with a compile-time error requiring the RHS of ==? or !=? to be constant.

### Description
1. Observed Behavior: When compiling with --assert, Verilator reports “Unsupported: RHS of ==? or !=? must be constant to be synthesizable” for a unique case statement that uses “inside” with a non-constant (variable) case item.
2. Verilog Feature: SystemVerilog “unique case … inside” statement, where case items may be variable expressions.
3. Phase Analysis: Elaboration. The error is emitted during compile-time transformation/instrumentation for assertions (uniqueness checks), not during parsing or runtime.

### Testcase (Verilog)
```verilog
module top(input logic [3:0] a, input logic [3:0] b, output logic y);
    always @* begin
        unique case (a) inside
            b:       y = 1'b1;
            default: y = 1'b0;
        endcase
    end
endmodule
```

### Affected_Files (C/C++)
[]