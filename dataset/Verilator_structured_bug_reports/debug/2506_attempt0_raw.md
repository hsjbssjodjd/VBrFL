### Summary
Slicing an unpacked array with a non-zero lower bound generates incorrect C++ indexing in Verilator, causing wrong simulation results and array-bounds warnings.

### Description
1. Observed Behavior:
   - When slicing and assigning within an unpacked array that has a non-zero origin (e.g., [3:6]), the generated C++ code indexes the array as if it were zero-based, leading to out-of-bounds access warnings and incorrect simulation values. Specifically, elements like index 6 do not receive the expected propagated value, and the C++ compiler warns that an index is past the end of the array.

2. Verilog Feature:
   - SystemVerilog unpacked arrays with non-zero lower bounds and slice (part-select) assignments on unpacked arrays (e.g., arr[4:6] <= arr[3:5]).

3. Phase Analysis:
   - RTL Optimization (Code Generation). The issue stems from incorrect index offset handling during Verilator’s C++ code generation (suspected around width/selection transformation), not parsing or runtime.

### Testcase (Verilog)
```verilog
module top(input clk);
    logic arr [3:6];
    int c = 0;
    always @(posedge clk) begin
        arr[3] <= 1'b1;
        arr[4:6] <= arr[3:5];
        c <= c + 1;
        if (c == 3) begin
            if (!arr[6]) $stop;
            $finish;
        end
    end
endmodule
```

### Affected_Files (C/C++)
["Vt__ALL.cpp", "Vt.cpp", "V3WidthSel.cpp"]