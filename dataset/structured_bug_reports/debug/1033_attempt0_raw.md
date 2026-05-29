### Summary
Incorrect simulation of bit-select on an enum field within a packed struct: each bit access returns the full enum value instead of the individual bit.

### Description
1. Observed Behavior: When bit-selecting individual bits of an enum typed field inside a packed struct, Icarus Verilog prints the full enum value (e.g., 6) for each bit access instead of the expected bit values (e.g., 1, 1, 0). Specifically, sig.t[2], sig.t[1], and sig.t[0] each evaluate to 6 rather than 1, 1, and 0.
2. Verilog Feature: SystemVerilog enum with an explicit packed base type (enum bit [2:0]) nested inside a packed struct, and bit-select indexing of the enum-typed field.
3. Phase Analysis: VVP Runtime Execution. The issue appears during simulation evaluation of bit-select on an enum within a packed struct, yielding incorrect values rather than a parsing or elaboration failure.

### Testcase (Verilog)
```verilog
module top;
    typedef enum bit [2:0] {
        E = 3'b110
    } E_t;

    typedef struct packed {
        E_t f;
    } S_t;

    S_t s;

    initial begin
        s.f = E;
        $display("%d %d %d", s.f[2], s.f[1], s.f[0]);
    end
endmodule
```

### Affected_Files (C/C++)
[]