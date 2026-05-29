### Summary
VPI string value reads (binary, octal, hex) are truncated due to a fixed-size buffer, causing incorrect results for wide signals.

### Description
1. Observed Behavior: When reading values via VPI in string formats (binary, octal, hex), the returned strings are limited by a static buffer, resulting in truncated data for wide vectors. This leads to incomplete or incorrect string values being observed by VPI clients (e.g., cocotb), rather than full-width representations.
2. Verilog Feature: VPI (PLI 2.0) value retrieval of wide logic vectors using vpi_get_value with formats such as vpiBinStrVal, vpiOctStrVal, and vpiHexStrVal.
3. Phase Analysis: VVP Runtime Execution (simulation runtime) — the issue occurs when the simulator serves VPI value read requests during execution.

### Testcase (Verilog)
```verilog
module top;
    reg [4095:0] wide;
    initial begin
        wide = {1024{4'hA}}; // 4096-bit vector to trigger large string reads via VPI
        #1 $finish;
    end
endmodule
```

### Affected_Files (C/C++)
["include/verilated_vpi.cpp"]