### Summary
Verilator generates a C++ varargs call for $display that includes an associative array argument without a corresponding format specifier, causing a C++ compile-time error.

### Description
1. Observed Behavior: The generated C++ fails to compile with an error stating that a non-trivial type (VlAssocArray<IData, VlWide<8>>) is passed through a variadic function (VL_WRITEF), which is not allowed and will abort at runtime.
2. Verilog Feature: SystemVerilog $display with a format string, use of the special %m token (which does not consume an argument), and an associative array being provided as an extra argument without a matching % format.
3. Phase Analysis: Elaboration/code generation phase, where Verilator emits C++ for the Verilog design; the error occurs during C++ compilation of the generated code, not during simulation runtime.

### Testcase (Verilog)
```verilog
module top;
    typedef logic [255:0] wide_t;
    wide_t mem[int unsigned];  // associative array value is wide to map to VlWide<8>

    string testfile = "foo";

    initial begin
        mem[0] = '0;  // ensure the associative array is instantiated
        // Extra argument 'mem' has no corresponding '%' in the format string
        $display("[%0t] Loading %s into %m\n", $time, testfile, mem);
    end
endmodule
```

### Affected_Files (C/C++)
["Vtop___024root__DepSet_h84412442__3.cpp"]