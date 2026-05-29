### Summary
Icarus Verilog 11.0 mis-handles constant extraction from a SystemVerilog interface: hierarchical reference to an interface parameter in a localparam fails at compile time, and $bits on an interface reg evaluates incorrectly to 0 at compile time (though correct at runtime).

### Description
1. Observed Behavior:
   - Using an interface parameter in a localparam (e.g., localparam CT1 = sub.A) fails at compile time.
   - Evaluating $bits on an interface reg in a localparam (e.g., localparam CT3 = $bits(sub.C)) yields 0 at compile time, but at runtime $bits(sub.C) evaluates correctly to 1001.
   - Evaluating $bits on an interface parameter-derived vector (e.g., localparam CT2 = $bits(sub.B)) works and yields 1001 at compile time.
2. Verilog Feature:
   - SystemVerilog interfaces with parameters and members.
   - Hierarchical reference to interface parameters.
   - Constant expression evaluation in localparam.
   - $bits operator on interface members (parameter-defined vector and reg).
3. Phase Analysis:
   - Elaboration: constant evaluation/width computation is incorrect for interface parameter references and $bits on interface reg.
   - Parsing: no issues indicated.
   - RTL Optimization: not implicated.
   - VVP Runtime Execution: runtime evaluation/printing returns correct values (1001), highlighting mismatch with compile-time elaboration.

### Testcase (Verilog)
```verilog
interface subm #(parameter X = 0, parameter Y = 0) ();
    parameter       A = X + Y;
    parameter [A:1] B = 0;
    reg       [A:1] C;
endinterface

module top;
    subm #( .X(1), .Y(1000) ) sub();

    localparam CT1 = sub.A;        // Fails at compile-time in Icarus 11.0
    localparam CT2 = $bits(sub.B); // Evaluates to 1001 at compile-time
    localparam CT3 = $bits(sub.C); // Incorrectly evaluates to 0 at compile-time
endmodule
```

### Affected_Files (C/C++)
[]