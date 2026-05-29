### Summary
Verilator crashes with an internal error when compiling a replication operator that uses a negative count, indicating an uninitialized numeric type access.

### Description
1. Observed Behavior: The compiler terminates with “Internal Error: ../V3Number.h:196: ‘num’ member accessed when data type is UNINITIALIZED”.
2. Verilog Feature: The replication operator (concatenation replication) with a negative count (e.g., {-1{...}}), evaluated as a constant expression.
3. Phase Analysis: Elaboration (constant folding and width evaluation during compile-time).

### Testcase (Verilog)
```verilog
module top;
    wire [7:0] y;
    assign y = {-1{1'b1}};
endmodule
```

### Affected_Files (C/C++)
["V3Number.h"]