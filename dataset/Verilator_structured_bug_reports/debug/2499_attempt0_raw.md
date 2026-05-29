### Summary
Verilator incorrectly handles little-endian unpacked array indexing within a packed struct, leading to wrong values during simulation.

### Description
1. Observed Behavior: When using a little-endian array range [0:4] inside a packed struct and assigning a packed constant to the struct, reading element c[0].a returns the value from the last array element (as if the array were big-endian) instead of the first, producing an incorrect simulation result.
2. Verilog Feature: SystemVerilog packed structs with an unpacked array field declared using a little-endian range (e.g., t1 [0:4] c;), and assignment of a packed literal to the struct followed by field access (t.c[0].a).
3. Phase Analysis: Elaboration (bit/field layout and index-to-bit mapping during lowering of structs/arrays into packed representations), not parsing or runtime execution.

### Testcase (Verilog)
```verilog
module top;
    typedef struct packed {
        logic [9:0] a;
    } t1;

    typedef struct packed {
        logic [6:0] b;
        t1 [0:4] c;  // little-endian array indexing
        logic d;
    } t2;

    t2 t;

    initial begin
        // b = 1111111, c[0..4] = 1000010000,1000011000,1000011100,1000011110,1000011111, d = 0
        t = 58'b1111111100001000010000110001000011100100001111010000111110;
        $displayb(t.b);
        $displayb(t.c[0].a);  // Expected 1000010000, observed 1000011111
        $displayb(t.d);
        $finish;
    end
endmodule
```

### Affected_Files (C/C++)
[]