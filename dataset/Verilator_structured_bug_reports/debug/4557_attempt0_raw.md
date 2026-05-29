### Summary
Verilator reports an elaboration-time error when binding an array of module instances with packed vector ports to an unpacked array of packed structs, and an alternative form compiles to invalid C++ types.

### Description
1. Observed Behavior:
   - When instantiating an array of modules whose ports are 2-bit packed vectors and connecting those ports to an unpacked array of a 2-bit packed struct, Verilator emits errors stating the signal is “not an unpacked array, but is in an unpacked array context,” referencing internal VARREF names for the instance array outputs.
   - If the packed struct array is replaced with an unpacked array of packed vectors (e.g., bit [1:0] arr[2]), Verilator accepts the design but generates C++ that fails to compile with a type conversion error: “cannot convert from 'VlUnpacked<CData,2>' to 'T_Value'.”

2. Verilog Feature:
   - SystemVerilog unpacked arrays of packed structs (typedef struct packed) used as top-level signals.
   - Array of module instances (module_name inst_name [N] (...)) with port binding to unpacked arrays.
   - Type compatibility between packed structs and packed vectors in port connections.

3. Phase Analysis:
   - Primary failure: Elaboration (port binding/type checking for array-of-instances reports incorrect unpacked array context).
   - Secondary failure (alternative test with packed vectors): C++ code generation/type emission leading to host compiler error (post-elaboration backend codegen).

### Testcase (Verilog)
```verilog
module dut(input bit [1:0] in, output bit [1:0] out);
    assign out = in;
endmodule

module top;
    typedef struct packed { bit one; bit two; } ps;
    ps in  [2] = '{ '{1'b1, 1'b0}, '{1'b0, 1'b1} };
    ps out [2];
    dut u [2] (.in(in), .out(out));
endmodule
```

### Affected_Files (C/C++)
[]