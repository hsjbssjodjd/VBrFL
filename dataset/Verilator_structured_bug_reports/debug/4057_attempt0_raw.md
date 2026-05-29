### Summary
Verilator-generated C++ code references a local variable before its declaration, causing a compile-time error.

### Description
- Observed Behavior: The emitted C++ from Verilator uses the temporary variable __Vilp in a while-loop condition before the variable is declared later in the function, leading to a C++ compilation error (“variable used before declaration”).
- Verilog Feature: SystemVerilog procedural for-loop logic inside combinational blocks (e.g., an always_comb with a for loop iterating over bit indices).
- Phase Analysis: Elaboration/code generation phase (the error occurs when generating C++ from the Verilog design, prior to any runtime execution).

### Testcase (Verilog)
```verilog
module top(input logic [47:0] a, output logic [47:0] y);
    always_comb begin
        for (int i = 0; i <= 47; i++) begin
            y[i] = a[i];
        end
    end
endmodule
```

### Affected_Files (C/C++)
[]