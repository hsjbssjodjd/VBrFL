### Summary
Verilator crashes with a segmentation fault when compiling a module that declares an unpacked array of packed “string-like” regs as an output (i.e., an array of strings).

### Description
1. Observed Behavior:
   - Verilator emits an internal fault and segfaults during compilation with a stack trace pointing to WidthVisitor::visit in V3Width.cpp:163.
   - The crash occurs when declaring an output reg that is a packed vector (for string storage) with an unpacked array dimension (i.e., an array of strings).
   - If the array is split into separate scalar outputs (no unpacked array), the design compiles without warnings.

2. Verilog Feature:
   - SystemVerilog unpacked array of packed vectors used to represent strings (an array of “string-like” bit vectors), with assignments performed via $sformat to individual elements.

3. Phase Analysis:
   - The fault occurs during the compilation’s width computation pass (WidthVisitor), which is part of RTL Optimization after parsing/elaboration.

### Testcase (Verilog)
```verilog
module top (
    output reg [8*16-1:0] instruction_str [1:0]
);
endmodule
```

### Affected_Files (C/C++)
["V3Width.cpp"]