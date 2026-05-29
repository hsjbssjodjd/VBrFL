### Summary
Verilator fails to type-check the argument to $countones, allowing an unpacked array and only reporting a C++ compilation error in the generated code.

### Description
- Observed Behavior: Verilation succeeds without diagnostics, but the generated C++ fails to compile with a type mismatch error: VL_COUNTONES_I is invoked with a VlUnpacked<unsigned char, 4> (unpacked array) instead of a packed integral type (IData), leading to a compile-time error.
- Verilog Feature: SystemVerilog system function $countones and the distinction between packed vectors vs. unpacked arrays (here, an unpacked array of 1-bit logic elements).
- Phase Analysis: The issue is a missing semantic/type check during Elaboration; the error only manifests later during C++ compilation of the generated model.

### Testcase (Verilog)
```verilog
module top;
    logic my_vec [4];  // unpacked array of 1-bit elements
    int count_ones;
    initial begin
        count_ones = $countones(my_vec);  // should be rejected: requires scalar/packed
    end
endmodule
```

### Affected_Files (C/C++)
["Vtest___024root__DepSet_hc07518e4__0__Slow.cpp"]