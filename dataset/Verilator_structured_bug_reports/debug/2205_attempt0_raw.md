### Summary
Verilator incorrectly reports a duplicate typedef declaration when a typedef is declared inside a generate-for loop; moving the typedef outside the loop avoids the error.

### Description
1. Observed Behavior: Declaring a typedef inside a generate-for loop triggers a “Duplicate declaration of TYPEDEF” error in Verilator. The same code compiles with other tools (e.g., VCS), and moving the typedef outside the loop eliminates the error.
2. Verilog Feature: SystemVerilog typedef declared within a generate-for block (with genvar and a named generate block), potentially involving a packed struct.
3. Phase Analysis: Elaboration. The issue arises during generate unrolling and scope handling, where typedef symbols from different generate iterations are incorrectly treated as duplicates in the same scope.

### Testcase (Verilog)
```verilog
module top;
    parameter N = 2;
    genvar i;
    for (i = 0; i < N; i++) begin : genblk
        typedef struct packed { logic [7:0] a; } t_t;
        t_t s;
    end
endmodule
```

### Affected_Files (C/C++)
[]