### Summary
Tracing of SystemVerilog unpacked arrays with negative index ranges is incorrect, resulting in incomplete/misnamed VCD entries.

### Description
- Observed Behavior: When tracing an unpacked array declared with a negative index range (e.g., logic [7:0] unpacked_array[-2:0];), the generated VCD contains only entries for the base signal and index 0, while entries for negative indices (-1, -2) are missing or not correctly emitted. The VCD shows:
  - $var wire 8 # unpacked_array [7:0] $end
  - $var wire 8 % unpacked_array(0) [7:0] $end
- Verilog Feature: SystemVerilog unpacked arrays with a negative index range; VCD tracing/signal naming for array elements.
- Phase Analysis: VVP Runtime Execution (trace generation/emission of VCD variable definitions and values during simulation).

### Testcase (Verilog)
```verilog
module top;
    logic [7:0] unpacked_array[-2:0];

    initial begin
        unpacked_array[-2] = 8'hA2;
        unpacked_array[-1] = 8'hA1;
        unpacked_array[0]  = 8'hA0;
        $dumpfile("test.vcd");
        $dumpvars(0, top);
        #1 $finish;
    end
endmodule
```

### Affected_Files (C/C++)
[]