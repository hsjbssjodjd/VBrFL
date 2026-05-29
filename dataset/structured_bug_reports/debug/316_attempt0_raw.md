### Summary
Incorrect simulation behavior: interaction between specify path delays and pulldown primitives causes tri-state bus to resolve wrongly on latest master.

### Description
1. Observed Behavior:
   - A tri-state buffer module with specify path delays misbehaves when combined with pulldown primitives on the driven bus.
   - When output enable is active (nOE=0), the bus B is expected to follow input A, but on latest master it conflicts or is pulled down, causing the first check to fail.
   - When output is disabled (nOE=1), B should be Z and the pulldown should drive it to 0; that part works when the test is adjusted, but the original test fails in the presence of the specify block.
   - The test passes if the specify block is removed or if the pulldown is replaced by declaring the net as tri0 (i.e., without explicit pulldown primitives). It also passes on older versions/EDA Playground.

2. Verilog Feature:
   - Specify block with module path delays (e.g., (A => B), (nOE *> B)).
   - Tri-state continuous assignments driving inout nets.
   - Strength/resolution interaction with pulldown primitives on tri nets.

3. Phase Analysis:
   - Most likely in VVP Runtime Execution (simulation engine). Parsing and elaboration are fine; the issue manifests as incorrect runtime resolution/timing behavior when applying specify delays alongside pulldown strengths.

4. Additional Notes:
   - Inline delays on the assign statement work correctly; the issue appears specific to specify-based timing.

### Testcase (Verilog)
```verilog
`timescale 1ns/1ps

module tri_buf(
    input  wire A,
    input  wire nOE,
    inout  tri  B
);
    // Path delays via specify appear to trigger the issue
    specify
        (A   => B) = (10);
        (nOE *> B) = (10);
    endspecify

    // Tri-state buffer: drive A when enabled, otherwise Z
    assign B = nOE ? 1'bz : A;
endmodule

module top;
    reg  nOE;
    wire A = 1'b1;
    tri  B;

    // External weak pulldown on the bus
    pulldown pd(B);

    tri_buf dut(.A(A), .nOE(nOE), .B(B));

    initial begin
        // Expect B to follow A when enabled
        nOE = 1'b0;
        #100;
        if (B !== 1'b1) begin
            $display("FAILED 1: B=%b expected 1", B);
            $finish;
        end

        // Expect B to be pulled down when disabled (Z + pulldown => 0)
        nOE = 1'b1;
        #100;
        if (B !== 1'b0) begin
            $display("FAILED 2: B=%b expected 0", B);
            $finish;
        end

        $display("PASS");
        $finish;
    end
endmodule
```

### Affected_Files (C/C++)
[]