### Summary
VPI returns incorrect bounds for unpacked array ranges: vpiLeftRange always yields the higher index and vpiRightRange the lower index, ignoring the declared left/right order.

### Description
1. Observed Behavior: When querying an unpacked array with vpi_handle(vpiLeftRange, array_hdl), the handle’s value is always the larger bound of the array’s range; vpi_handle(vpiRightRange, array_hdl) always yields the smaller bound. This is incorrect for ascending ranges (e.g., [2:3]), where left should be 2 and right should be 3. The provided test changes an array declaration to [2:3] and expects 2 for vpiLeftRange and 3 for vpiRightRange, but Verilator returns the opposite.
2. Verilog Feature: VPI access to unpacked array ranges via vpiLeftRange and vpiRightRange on a reg unpacked array declaration with an ascending range (e.g., reg [N:0] arr[2:3]).
3. Phase Analysis: Elaboration. The incorrect mapping of left/right to high/low bounds appears to be established when building VPI handles/constant objects for array ranges during elaboration, leading to wrong values being returned at runtime.

### Testcase (Verilog)
```verilog
module top;
    reg [7:0] quads[2:3];
endmodule
```

### Affected_Files (C/C++)
["test_regress/t/t_vpi_var.cpp"]