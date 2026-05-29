### Summary
Accessing a member of a SystemVerilog interface array element using single index selection (my_if[N]) results in a compilation error, indicating a regression in member selection handling.

### Description
1. Observed Behavior: The compiler reports the error "Member selection of non-struct/union object 'ARRAYSEL' which is a 'IFACEREFDTYPE'" when attempting to access a member via my_if[N].member on an interface array. In contrast, passing or using a range selection (my_if[0:N-1]) still works as expected.
2. Verilog Feature: SystemVerilog interface arrays and member selection (dot) on an indexed interface array element.
3. Phase Analysis: Elaboration phase (semantic/type checking and name resolution), not parsing or runtime execution.

### Testcase (Verilog)
```verilog
interface my_if;
    logic a;
endinterface

module top;
    localparam int N = 2;
    my_if ifs [N] ();      // Interface array
    logic q;

    // Regression: member selection of an indexed interface array element
    assign q = ifs[N-1].a; // Triggers: "Member selection of non-struct/union object 'ARRAYSEL' which is a 'IFACEREFDTYPE'"
endmodule
```

### Affected_Files (C/C++)
[]