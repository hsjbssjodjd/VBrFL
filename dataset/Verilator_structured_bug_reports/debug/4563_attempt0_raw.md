### Summary
Verilator’s shift operator handling incorrectly re-evaluates the right-hand-side expression when it has side effects, causing unintended multiple side effects and wrong results.

### Description
- Observed Behavior: When compiling a shift expression like lhs << rhs, Verilator rewrites it to guard against undefined C/C++ shifts by duplicating rhs, e.g., (rhs >= $bits(rhs)) ? 0 : (lhs << rhs). If rhs has side effects (e.g., i++ or a function with side effects), this duplication causes rhs to be evaluated more than once, leading to incorrect side effects and results.
- Verilog Feature: Shift operators (<<, >>) with a right-hand-side expression that has side effects (e.g., ++, function calls with side effects).
- Phase Analysis: RTL Optimization (lowering/IR transformation/code generation), as the incorrect behavior arises from a compile-time transformation that duplicates the RHS expression, which then manifests as incorrect behavior during simulation of the generated code.

### Testcase (Verilog)
```verilog
module top;
    int i;
    int lhs;
    int r;
    initial begin
        i = 0;
        lhs = 1;
        r = lhs << i++;  // RHS has side effect; must be evaluated once
        $display("i=%0d r=%0d", i, r);
        if (i != 1) $error("Side effect evaluated multiple times: i=%0d", i);
        $finish;
    end
endmodule
```

### Affected_Files (C/C++)
[]