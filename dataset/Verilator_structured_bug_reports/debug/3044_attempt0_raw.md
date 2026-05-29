### Summary
Verilator produces incorrect $write output (truncated hex digits) when formatting a concatenation that includes a high-order part-select, due to a regression in constant-folding optimization.

### Description
1. Observed Behavior: Printing with $write("%08x\n", {16'h0, cnt[31:16]}) outputs only "0000" instead of the expected "00000000". The similar expression using the low half ({16'h0, cnt[15:0]}) prints correctly. This indicates the value width is being truncated to 16 bits before formatting, despite the 32-bit formatting directive.
2. Verilog Feature: System task $write with C-style format string; concatenation {}; part-select cnt[31:16] and cnt[15:0]; zero-extension via concatenation; simple counter logic.
3. Phase Analysis: RTL Optimization. The issue is linked to a constant-folding pass (V3Const) that rewrites bitwise/shift/mask patterns, leading to incorrect width propagation before simulation/code generation.

### Testcase (Verilog)
```verilog
module top;
    reg [31:0] cnt;
    initial begin
        cnt = 32'd0;
        $write("%08x\n", {16'h0, cnt[15:0]});
        $write("%08x\n", {16'h0, cnt[31:16]}); // incorrect printout: truncates to "0000"
        $finish;
    end
endmodule
```

### Affected_Files (C/C++)
["src/V3Const.cpp"]