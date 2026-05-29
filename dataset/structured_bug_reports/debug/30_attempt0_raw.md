### Summary
Compilation crashes with an assertion failure when evaluating a mixed real/integer expression inside a conditional operator, causing a width mismatch.

### Description
1. Observed Behavior: The compiler aborts with an assertion failure: "test.v:2: assert: eval_tree.cc:1029: failed assertion rval.len() == wid".
2. Verilog Feature: Continuous assignment using the conditional operator (?:) with mixed numeric types, specifically a real literal (1.0) multiplied by an integer within the true branch, assigned to a 4-bit vector.
3. Phase Analysis: Elaboration (expression evaluation and width inference during compile-time) is the most likely phase where the failure occurs.

### Testcase (Verilog)
```verilog
module top(output [3:0] y);
assign y = 1 * (1 ? (1.0 * 0) : 0);
endmodule
```

### Affected_Files (C/C++)
["eval_tree.cc"]