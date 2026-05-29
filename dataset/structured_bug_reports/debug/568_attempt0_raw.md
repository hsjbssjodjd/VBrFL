### Summary
Icarus Verilog compilation hangs when elaborating a generate-for loop that decrements a genvar using the "--" operator with a termination condition "i >= 0".

### Description
1. Observed Behavior: The compiler enters an infinite hang during compilation when processing a generate-for loop that decrements a genvar (i--) with a non-negative termination condition (i >= 0). A warning is printed: "verinum::as_long() truncated 32 bits to 31, returns 2147483647", and the process requires manual interruption (Ctrl-C).
2. Verilog Feature: SystemVerilog generate-for loop using a genvar with a decreasing iteration (i--) and a non-negative bound check (i >= 0).
3. Phase Analysis: Elaboration. The hang occurs during compile-time evaluation and expansion of the generate constructs, not during parsing or runtime execution.

### Testcase (Verilog)
```verilog
module top(input [7:0] a, output [7:0] res);
  genvar i;
  generate
    for (i = 7; i >= 0; i--) begin
      assign res[i] = a[i];
    end
  endgenerate
endmodule
```

### Affected_Files (C/C++)
[]