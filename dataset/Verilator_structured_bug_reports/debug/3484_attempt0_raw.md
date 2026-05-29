### Summary
Passing an empty string argument to $display/$write causes Verilator to emit NUL bytes in the generated format string, truncating output and suppressing the immediately following $display/$write.

### Description
1. Observed Behavior: When a $display (or $write) call includes an empty string argument (e.g., $display("testing", "")), the generated C++ emits a VL_WRITEF with embedded NUL bytes (\000). This prematurely terminates the format string at runtime, so only the text before the first NUL is printed; additionally, a subsequent $display/$write gets merged into the same VL_WRITEF and its output is not shown. If the first argument is an empty string (e.g., $display("", "testing")), the problem does not occur.
2. Verilog Feature: System tasks $display and $write with multiple string arguments, including an empty string literal "".
3. Phase Analysis: Elaboration. The issue stems from code generation/constant folding that merges and flattens $display/$write arguments and consecutive calls, incorrectly handling empty string arguments by inserting NULs into the emitted format string.

### Testcase (Verilog)
```verilog
module top;
  initial begin
    $display("testing", "");
    $display("this will not be printed");
  end
endmodule
```

### Affected_Files (C/C++)
[]