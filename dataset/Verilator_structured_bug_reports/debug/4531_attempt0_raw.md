### Summary
Verilator 5.016 triggers an internal error when using the streaming operator on a packed struct, a regression from prior versions.

### Description
1. Observed Behavior:
   - Compilation fails with an internal error: "Internal Error: ... V3AstNodeDType.h:1133: call isCompound on subdata type, not reference" when applying a streaming operator to a packed struct value.
   - The issue is avoided by explicitly casting the struct expression to a bit-vector using $bits(d)'(d) before streaming.

2. Verilog Feature:
   - SystemVerilog streaming concatenation operator ({<<{...}}) applied to a packed struct (typedef struct packed ...).
   - Type casting to a bit-vector is used as a workaround.

3. Phase Analysis:
   - Elaboration/type-checking phase. The code parses correctly, and the error originates from AST datatype handling (V3AstNodeDType.h), indicating a compile-time elaboration/type resolution bug rather than runtime.

### Testcase (Verilog)
```verilog
module top;
  typedef struct packed {
    logic [63:0] dummy;
  } data_t;

  function automatic logic [63:0] reverse(data_t d);
    return {<<{d}};
  endfunction

  data_t x;
  logic [63:0] y;
  assign y = reverse(x);
endmodule
```

### Affected_Files (C/C++)
["V3AstNodeDType.h"]