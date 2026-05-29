### Summary
Verilator generates invalid C++ (missing semicolon) when compiling a SystemVerilog associative array call to first(), causing a C++ compilation error.

### Description
1. Observed Behavior: The generated C++ code is missing a semicolon after a call to an associative array method first(), resulting in a C++ compile error: “expected ‘;’ before ‘VL_FINISH_MT’”. The emitted line concatenates the method call and the VL_FINISH_MT macro without a separator.
2. Verilog Feature: SystemVerilog associative arrays with the array locator method first(index_variable).
3. Phase Analysis: Elaboration. The issue arises from incorrect C++ code generation, manifesting as a downstream C++ compilation failure.

### Testcase (Verilog)
```verilog
module top;
    logic [15:0] aa [integer];
    initial begin
        integer idx;
        aa.first(idx);
        $finish;
    end
endmodule
```

### Affected_Files (C/C++)
["Vtest__ALL.cpp", "Vtest___024root__DepSet_hc07518e4__0__Slow.cpp"]