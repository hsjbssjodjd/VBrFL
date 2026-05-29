### Summary
Verilator’s code generation for struct-to-string (VL_TO_STRING) incorrectly calls VL_TO_STRING_W without the required width argument, causing a C++ compile error in the generated code.

### Description
- Observed Behavior: During host C++ compilation of Verilator-generated sources, g++ reports errors indicating an invalid conversion and too few arguments when calling VL_TO_STRING_W. The generated code calls VL_TO_STRING_W on a wide (VlWide<N>) field without passing the required width (words) parameter, e.g., VL_TO_STRING_W(obj.__PVT__next) instead of VL_TO_STRING_W(words, obj.__PVT__next). This yields errors such as “invalid user-defined conversion from 'const VlWide<8>' to 'int'” and “too few arguments to function 'std::string VL_TO_STRING_W(int, WDataInP)'”.
- Verilog Feature: SystemVerilog unpacked structs (potentially nested) containing wide packed logic vectors; printing/formatting of aggregates (e.g., $display with %p) that triggers generation of a struct-to-string helper.
- Phase Analysis: Elaboration (code generation/C++ emission). The issue manifests when compiling the generated C++ after Verilator produces incorrect calls, not at runtime.

### Testcase (Verilog)
```verilog
module top;
    typedef struct {
        logic [255:0] next;  // Wide packed vector to trigger VL_TO_STRING_W
    } inner_t;

    typedef struct {
        inner_t s;  // Nested struct member
    } outer_t;

    outer_t v;

    initial begin
        v.s.next = 256'h1;
        // Printing a struct triggers generation of a to-string helper
        $display("%p", v);
        $finish;
    end
endmodule
```

### Affected_Files (C/C++)
["Vtop__ALL.cpp", "Vtop_acrp__DepSet_h3e320eb0__0.cpp", "Vtop.h", "Vtop.cpp", "/usr/local/share/verilator/include/verilated.h", "/usr/local/share/verilator/include/verilated_types.h"]