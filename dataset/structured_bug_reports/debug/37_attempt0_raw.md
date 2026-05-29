### Summary
Icarus Verilog incorrectly computes expression width/sign when an unsized constant appears in a conditional operator, leading to an incorrect simulation result.

### Description
1. Observed Behavior: The design prints "0000011111111110" instead of the expected "1111111111111110". The false branch constant 0 in the conditional expression does not force the expression width (and implicit signedness) to at least 32 bits, causing a logical right shift outcome instead of the intended arithmetic right shift result.
2. Verilog Feature: Conditional operator (?:) involving an unsized integer constant (0), expression width/sign rules, bitwise NOT (~), and arithmetic right shift (>>>).
3. Phase Analysis: Elaboration (expression width and signedness inference). The issue arises from front-end type/width resolution rather than parsing or runtime execution. The -gstrict-expr-width flag does not correct the behavior, indicating a bug in the elaboration/type inference logic.

### Testcase (Verilog)
```verilog
module top;
  wire [5:0] a;
  wire [15:0] y;
  assign a = ~0;
  assign y = 1 ? (~a >>> 5) : 0;
  initial #1 $display("%b", y);
endmodule
```

### Affected_Files (C/C++)
[]