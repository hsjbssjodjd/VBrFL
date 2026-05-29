### Summary
Field selection on members of nested packed structs is assigned the width of the entire inner struct, causing incorrect bit-width handling and port binding warnings.

### Description
1. Observed Behavior: When selecting a field (e.g., my_struct.test.a) from a nested packed struct, Icarus Verilog treats the field as having the width of the entire inner struct rather than the declared 1-bit width. This leads to port binding warnings (e.g., “expects 1 bits, got 4”) and pruning of high bits during compilation. In contrast, accessing fields from a non-nested packed struct behaves correctly.
2. Verilog Feature: SystemVerilog packed structs with nested packed structs and field selection (dot-access), used in module port connections.
3. Phase Analysis: Elaboration. The issue manifests during width/type resolution and port binding checks in the compiler’s elaboration phase, not during parsing or VVP runtime execution. The runtime values print correctly, but compile-time width inference is wrong.

### Testcase (Verilog)
```verilog
module m(input a);
endmodule

module top;
  typedef struct packed {
    struct packed {
      logic a;
      logic b;
    } s;
  } t_t;

  t_t v;

  m u(.a(v.s.a)); // Expected 1-bit, but treated as 2-bit (width of inner struct)
endmodule
```

### Affected_Files (C/C++)
[]