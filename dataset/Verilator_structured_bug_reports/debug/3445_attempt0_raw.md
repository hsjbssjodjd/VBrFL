### Summary
Verilator’s V3Const BitOpTree optimization incorrectly transforms expressions involving array-of-struct selections, causing loss of preceding bitwise and shift operations and resulting in incorrect simulation behavior.

### Description
1. Observed Behavior:
   - The ConstBitOpTreeVisitor loses context when descending expression trees containing an array selection (AstArraySel). Because AstArraySel is not handled, its subtree becomes “frozen,” and previously encountered operators (e.g., AstShiftR, AstNot) are dropped. This leads to incorrect optimized expressions and thus wrong simulation results, not a crash.

2. Verilog Feature:
   - SystemVerilog arrays of structs (packed structs), with array element selection and field access.
   - Bitwise operations: AND (&), NOT (~), and right shift (>>).

3. Phase Analysis:
   - RTL Optimization phase (specifically the V3Const BitOpTree optimization pass).

4. Additional Notes:
   - The issue manifests on expressions with paths such as AstAnd → AstShiftR → AstAnd → AstArraySel and AstAnd → AstNot → AstShiftR → AstAnd → AstArraySel.

### Testcase (Verilog)
```verilog
module top;
    typedef struct packed {
        logic [7:0] a;
        logic [7:0] b;
    } S;

    S arr [2];
    logic idx;

    logic [7:0] mask1 = 8'hFF;
    logic [7:0] mask2 = 8'h0F;

    // Path: AstAnd -> AstShiftR -> AstAnd -> AstArraySel
    logic [7:0] y1 = ((arr[idx].a & mask1) >> 2) & mask2;

    // Path: AstAnd -> AstNot -> AstShiftR -> AstAnd -> AstArraySel
    logic [7:0] y2 = (~(((arr[idx].a & mask1) >> 2))) & mask2;
endmodule
```

### Affected_Files (C/C++)
[]