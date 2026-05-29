### Summary
Verilator incorrectly treats a generated localparam as unsigned during generate-for unrolling, leading to a false INFINITELOOP warning on a signed for-loop comparison.

### Description
1. Observed Behavior:
   - Running Verilator on the provided design emits:
     - Warning-UNSIGNED: Comparison is constant due to unsigned arithmetic.
     - Warning-INFINITELOOP: Infinite loop (condition always true).
   - The warnings occur specifically in an instance produced by a generate-for loop and cause Verilator to exit, even though the SystemVerilog for-loop should terminate normally.
   - The infinite loop warning is a false positive caused by incorrect signedness propagation.

2. Verilog Feature:
   - Generate-for loop with genvar.
   - localparam defined inside the generate block and passed as a module parameter.
   - for-loop with a signed int loop variable compared against a parameter (>=) and decremented (i--).
   - Signed/unsigned arithmetic and comparison semantics.

3. Phase Analysis:
   - Elaboration: The issue most likely arises during generate unrolling and parameter value propagation (e.g., V3Unroll), where the localparam is marked unsigned, leading to incorrect comparison analysis and the false infinite loop detection.

4. You do not need to include reproduction steps.

### Testcase (Verilog)
```verilog
module top #(parameter PIPE = 4) ();
    genvar gi;
    generate
        for (gi = 0; gi < PIPE; gi++) begin : G
            localparam P_START = gi + 1;
            localparam P_STOP  = gi;
            sub #(.P_STOP(P_STOP)) u();  // P_START uses default 1
        end
    endgenerate
endmodule

module sub #(
    parameter P_START = 1,
    parameter P_STOP  = 0
) ();
    always @* begin
        for (int i = P_START; i >= P_STOP; i--) begin
            // Empty body; loop termination should be based on signed compare
        end
    end
endmodule
```

### Affected_Files (C/C++)
["V3Unroll.cpp", "V3Simulate.h"]