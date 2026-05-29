### Summary
Verilator prints values from multiple function calls in a single $display in the wrong order due to incorrect evaluation order of arguments, leading to reversed results.

### Description
1. Observed Behavior: A function with a static integer that increments on each call, when invoked twice within a single display operation, produces output in reverse order (e.g., prints 2 then 1 instead of 1 then 2).
2. Verilog Feature: SystemVerilog function with a static variable and side effects, invoked multiple times within a single $display argument list (ordering of function argument evaluation).
3. Phase Analysis: Elaboration (code generation/scheduling of expression evaluation leading to incorrect left-to-right argument evaluation semantics).

### Testcase (Verilog)
```verilog
module top;
  function int incr();
    static int s = 0;
    s++;
    return s;
  endfunction

  initial begin
    $display("%0d %0d", incr(), incr());
  end
endmodule
```

### Affected_Files (C/C++)
[]