### Summary
Incorrect simulation output: a ternary operator with a constant negated condition feeding $display("%s") fails to select the false-string branch and prints an empty string.

### Description
1. Observed Behavior: When using $display with a "%s" format and a ternary operator whose condition is a constant negation (!1), the false branch string ("NO") is not printed; the output is missing the string argument. Other cases (constant true condition, variable conditions) behave correctly.
2. Verilog Feature: Conditional (ternary) operator with string literals, logical negation of a constant (!1), and $display with "%s".
3. Phase Analysis: The issue most likely occurs during Elaboration (constant folding of the conditional expression returning a string). Parsing is fine, and VVP Runtime Execution handles variable conditions correctly, indicating the bug is not at runtime but in compile-time constant evaluation of the ternary with string operands.

### Testcase (Verilog)
```verilog
module top;
    initial begin
        $display("Const Negative %s", !1 ? "yes" : "NO");
        $finish;
    end
endmodule
```

### Affected_Files (C/C++)
[]