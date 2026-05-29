### Summary
Verilator raises a fatal error during $readmemh when the file ends before the specified final address even if the file includes address directives, and it does not error on out-of-range address directives.

### Description
1. Observed Behavior:
   - When invoking $readmemh("arr.hex", arr, 0, 7) with a file that includes address specifications (e.g., @3, @4), Verilator aborts with: "$readmem file ended before specified final address (IEEE 2017 21.4)".
   - Verilator accepts a trailing address directive outside the specified range (e.g., @8 when finish=7) without warning or error, contrary to the spec.
   - Duplicate writes to the same address are accepted without warnings (spec does not mandate a warning for this).

2. Verilog Feature:
   - System task $readmemh with start and finish address arguments, and use of address specifications within the memory file.

3. Phase Analysis:
   - VVP Runtime Execution (runtime/system task execution in the generated simulation).

### Testcase (Verilog)
```verilog
module top;
    reg [7:0] arr [0:7];
    initial begin
        $readmemh("arr.hex", arr, 0, 7);
        $finish;
    end
endmodule
```

### Affected_Files (C/C++)
["include/verilated.cpp"]