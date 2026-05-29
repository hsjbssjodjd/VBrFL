### Summary
In the Debian-packaged Icarus Verilog 9.7, a continuous assignment using the equality operator (==) produces an incorrect unknown (X) result during simulation, an issue not present in version 10.0.

### Description
1. Observed Behavior: A simple equality comparison in a continuous assignment, assign A = (B == C);, evaluates to X (unknown) regardless of driven values on B and C.
2. Verilog Feature: Continuous assignment with the logical equality operator (==) over scalar/vector signals.
3. Phase Analysis: VVP Runtime Execution (likely related to runtime evaluation and/or VPI interaction when driven by cocotb).

### Testcase (Verilog)
```verilog
module top;
    reg  [3:0] B, C;
    wire       A;

    assign A = (B == C);

    initial begin
        B = 4'h0; C = 4'h0;
        #1 $display("A=%b (expect 1)", A);
        C = 4'h1;
        #1 $display("A=%b (expect 0)", A);
        $finish;
    end
endmodule
```

### Affected_Files (C/C++)
[]