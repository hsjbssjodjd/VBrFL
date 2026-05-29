### Summary
Using $displayo on a $signed vector causes a runtime crash due to an unimplemented VPI value format in the vvp backend (__vpiVThrVec4Stack::vpi_get_value).

### Description
- Observed Behavior: During simulation, the executable aborts with an internal error: "vpi_get_value(<format=2>) not implemented for __vpiVThrVec4Stack", followed by an assertion failure in vpi_vthr_vector.cc:373 within __vpiVThrVec4Stack::vpi_get_value.
- Verilog Feature: The issue involves the combination of the $signed() cast on a 4-state vector and the $displayo system task (octal display).
- Phase Analysis: VVP Runtime Execution.

### Testcase (Verilog)
```verilog
module top;
    reg [15:0] r1;
    initial begin
        r1 = 16'b1101101111101010;
        $displayo($signed(r1));
    end
endmodule
```

### Affected_Files (C/C++)
["vpi_vthr_vector.cc"]