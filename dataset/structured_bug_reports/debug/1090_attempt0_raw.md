### Summary
The compiler fails to report an error when an entire unpacked array is driven both by a continuous assignment and a procedural assignment, which should be illegal.

### Description
1. Observed Behavior: The code compiles and is accepted without error even though the same whole unpacked array (q) is assigned by both a continuous assignment (assign q = p;) and a procedural assignment (initial q = '{0, 0};). This multi-driver situation on a variable should be rejected, but the tool does not detect it.
2. Verilog Feature: SystemVerilog unpacked arrays, whole-array assignment, continuous assignment to a whole array, and procedural assignment using an array literal. The issue also occurs when the array is connected to a module output port.
3. Phase Analysis: Elaboration. The conflict between continuous and procedural drivers on the same variable should be detected during elaboration when drivers and connectivity are resolved.

### Testcase (Verilog)
```verilog
module test;
    logic [7:0] p[1:0];
    logic [7:0] q[1:0];

    assign q = p;           // Continuous driver

    initial q = '{0, 0};    // Procedural driver to the same whole array
endmodule
```

### Affected_Files (C/C++)
[]