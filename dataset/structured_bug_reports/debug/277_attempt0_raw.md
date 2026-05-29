### Summary
The wildcard sensitivity list (@*) is incorrectly inferred, missing required signals and causing incorrect simulation results when functions and submodule outputs are used.

### Description
1. Observed Behavior: In a combinational always block using @(*), the output signal remains X and does not update as expected. Replacing @(*) with an explicit sensitivity list (e.g., @(i, os, b)) produces the correct behavior. This indicates that the inferred sensitivity list is missing at least the submodule-driven signal read in the block.
2. Verilog Feature: Wildcard sensitivity list (@* / @(*)) inference in the presence of function calls and signals driven by a submodule output; use of automatic function in an always block.
3. Phase Analysis: Elaboration. The issue arises from incorrect derivation of the sensitivity list during elaboration, leading to missing wake-up triggers during simulation.

### Testcase (Verilog)
```verilog
module example_module #(parameter WIDTH=4) (
    input  logic [WIDTH-1:0] i,
    output logic [WIDTH-1:0] o
);
    // Using the input twice is required to trigger the issue
    assign o = i & i;
endmodule

module top;
    logic [3:0] i, b, o;
    logic [3:0] is, os;

    example_module #(4) u_ex(.i(is), .o(os));

    function automatic logic [3:0] f(input logic [3:0] x, input logic [3:0] y);
        return x | y;
    endfunction

    // Bug: @(*) does not include all required signals (e.g., os)
    always @(*) begin
        is = f(i, b);
        o  = f(os, b);
    end

    initial begin
        i = 4'b0001;
        b = 4'b0000;
        #1;
    end
endmodule
```

### Affected_Files (C/C++)
[]