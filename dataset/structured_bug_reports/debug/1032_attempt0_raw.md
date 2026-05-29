### Summary
$left and $right return unknown (x) when applied to a packed struct field, while $bits returns the correct size, indicating incorrect simulation behavior.

### Description
1. Observed Behavior: When calling $left(sig.f) and $right(sig.f) on a field f within a packed struct, the simulator prints x for both values instead of the expected bounds (7 and 0). In the same context, $bits(sig.f) correctly returns 8.
2. Verilog Feature: SystemVerilog packed struct field selection combined with array querying system functions $left, $right, and $bits.
3. Phase Analysis: VVP Runtime Execution. The type/width ($bits) is known, but the runtime computation of $left/$right for a packed struct member yields unknown, suggesting the runtime does not retain or query the index orientation for the struct field expression.

### Testcase (Verilog)
```verilog
module top;
    typedef struct packed { logic [7:0] f; } S;
    S sig;
    initial $display("%0d %0d %0d", $left(sig.f), $right(sig.f), $bits(sig.f));
endmodule
```

### Affected_Files (C/C++)
[]