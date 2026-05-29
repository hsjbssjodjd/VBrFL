### Summary
Using an interface parameter as a generate for-loop bound resolves to the wrong value, causing incorrect loop iteration counts during elaboration.

### Description
1. Observed Behavior: In a module that receives an interface with an overridden parameter (WIDTH=20), the unpacked array dimension using g.WIDTH correctly resolves to 20, but the generate for-loop bound using g.WIDTH incorrectly resolves to 10 (the original top-level interface WIDTH). This results in fewer loop iterations and missing generated assignments compared to using a literal 20.
2. Verilog Feature: SystemVerilog interface with parameter override, hierarchical parameter reference (g.WIDTH), generate for-loop with genvar, and unpacked array dimensions.
3. Phase Analysis: Elaboration. The bug manifests during constant evaluation and expansion of generate constructs, where the interface parameter binding for the loop bound is resolved inconsistently compared to array sizing.

### Testcase (Verilog)
```verilog
interface intf #(parameter WIDTH = 10) (input clk);
endinterface

module u (intf g);
    logic [3:0] array[g.WIDTH:0]; // Correctly uses WIDTH=20 when passed overriden interface
    genvar i;
    generate
        for (i = 0; i != g.WIDTH; i = i + 1) begin : genblk // Incorrectly uses WIDTH=10
            assign array[i] = 4'd7;
        end
    endgenerate
endmodule

module t (intf g);
    intf #(.WIDTH(20)) h (.clk(g.clk)); // Override WIDTH
    u i_u (.g(h)); // Pass overridden interface
endmodule

module top (input clk);
    intf #(.WIDTH(10)) g (.clk(clk));
    t i_t (.g(g));
endmodule
```

### Affected_Files (C/C++)
["Vtop___024root__DepSet_heccd7ead__0__Slow.cpp", "Vtop___024root.h"]