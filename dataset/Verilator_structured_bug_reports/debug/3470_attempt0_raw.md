### Summary
Verilator 4.222 produces incorrect combinational expression results, causing a false single-bit ECC error indication during simulation.

### Description
1. Observed Behavior:
   - Running the SweRV EL2 CoreMark test produces different scores under Verilator 4.222 compared to irun and Verilator 4.210.
   - The issue was traced to the LSU ECC decoder (rvecc_decode in design/lib/beh_lib.sv), where the single-bit error signal (single_ecc_error_lo_any) is incorrectly asserted in Verilator 4.222.
   - This module is pure combinational logic; the incorrect assertion leads to degraded benchmark performance.

2. Verilog Feature:
   - Pure combinational continuous assignments involving parity/ECC logic.
   - Likely use of reduction operators (notably reduction XNOR "~^" or XOR "^") and comparisons that determine single-bit error flags.
   - The bug manifests as wrong evaluation and/or width handling of reduction operators within expressions used for ECC parity and syndrome checks.

3. Phase Analysis:
   - RTL Optimization: The discrepancy between versions (4.210 vs 4.222) and the nature of “wrong expression evaluation” strongly indicates an issue in expression simplification/constant folding or operator handling during RTL optimization/elaboration rather than parsing or runtime.

4. Notes:
   - The affected design files: design/lib/beh_lib.sv (rvecc_decode) and design/lsu/el2_lsu_ecc.sv (lsu_ecc_decode_lo instantiation).

### Testcase (Verilog)
```verilog
module top;
    // Minimal combinational ECC-like parity check using reduction XNOR.
    // The single_ecc_error flag should be 0 for the chosen data pattern.
    reg  [7:0] d;
    wire       parity_calc;        // Expected to be 1-bit: ~^(d)
    wire       single_ecc_error;   // Should be 0

    assign parity_calc      = ~^d;           // reduction XNOR over vector 'd'
    assign single_ecc_error = (parity_calc != 1'b1); // expect false (0)

    initial begin
        d = 8'hA5; // 0b1010_0101 has even parity: ^d==0 so ~^d==1
        #1;
        // Expect single_ecc_error == 0; a wrong width/evaluation of ~^ could yield 1
        if (single_ecc_error !== 1'b0) $display("BUG: wrong expression evaluation");
        else $display("OK");
        $finish;
    end
endmodule
```

### Affected_Files (C/C++)
[]