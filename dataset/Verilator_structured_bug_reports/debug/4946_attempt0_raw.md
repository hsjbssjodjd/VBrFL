### Summary
Verilator 5.022/5.023 generates C++ code that passes a std::string literal to a function expecting a const char*, causing a compile-time error.

### Description
1. Observed Behavior: When compiling the C++ output produced by Verilator 5.022 (and 5.023), the build fails with “cannot convert ‘std::__cxx11::basic_string<char>’ to ‘const char*’” in VCARRY__Syms.cpp during a call to VerilatedScope::configure; the problematic argument is a string literal with the C++14 "s" suffix producing a std::string. This did not occur with Verilator 5.015.
2. Verilog Feature: Hierarchical scope naming involving internal operator instances (e.g., $mul$ from a multiplication) combined with an escaped instance identifier containing a backslash followed by digits (e.g., “\000”) that leads Verilator to emit a std::string literal in generated C++.
3. Phase Analysis: Elaboration (C++ code generation of symbol/scopes), where Verilator constructs scope names and emits the VerilatedScope::configure calls.

### Testcase (Verilog)
```verilog
module child(input [7:0] a, input [7:0] b, output [7:0] y);
    assign y = a * b;
endmodule

module top;
    wire [7:0] a;
    wire [7:0] b;
    wire [7:0] y;
    assign a = 8'd2;
    assign b = 8'd3;

    // Escaped instance name includes "\000" to trigger problematic scope string emission
    child \nfs_scratch\000ID (.a(a), .b(b), .y(y));
endmodule
```

### Affected_Files (C/C++)
["VCARRY__ALL.cpp", "VCARRY__Syms.cpp", "verilated.h"]