### Summary
Compiler assertion failure occurs on invalid nested bit/part-select indexing, instead of reporting a user-friendly error.

### Description
1. Observed Behavior: Compiling the provided invalid Verilog triggers an assertion failure: "assert: elab_expr.cc:4696: failed assertion prefix_indices.size()+1 == net->sig()->packed_dims().size()", rather than emitting a diagnostic error message.
2. Verilog Feature: Nested indexing using a bit-select followed by a part-select on a packed vector (e.g., WDATA[0][3:0]).
3. Phase Analysis: Elaboration. The assertion originates from elab_expr.cc during expression elaboration, indicating the error occurs after parsing while resolving indices and dimensions.

### Testcase (Verilog)
```verilog
module top;
    wire [15:0] WDATA;
    wire [3:0] y;
    assign y = WDATA[0][3:0];
endmodule
```

### Affected_Files (C/C++)
["elab_expr.cc"]