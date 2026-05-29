### Summary
Icarus Verilog 10.1 crashes with a segmentation fault when a numerical literal is assigned to a SystemVerilog enum variable instead of using one of the named enumerators.

### Description
1. Observed Behavior: The compiler segfaults when an enum-typed variable is assigned a raw numeric constant that is not among the enum’s named values.
2. Verilog Feature: SystemVerilog enum type and assignment of integer literals to enum variables.
3. Phase Analysis: Elaboration (type checking and enum value handling during compile-time appears to trigger the crash rather than runtime execution).

### Testcase (Verilog)
```verilog
module top;
    typedef enum logic [1:0] { A = 2'd0, B = 2'd1 } e_t;
    e_t x;
    initial begin
        x = 2; // numeric constant not a named enumerator
    end
endmodule
```

### Affected_Files (C/C++)
[]