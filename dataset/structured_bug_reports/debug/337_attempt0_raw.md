### Summary
Icarus Verilog incorrectly allows a 2-state SystemVerilog int to hold an X value when assigned from a function return, violating required 4-state to 2-state conversion semantics during simulation.

### Description
1. Observed Behavior: Assigning the result of a function (that effectively returns an unknown X) to a 2-state int results in the int variable becoming X, and printing shows "x" instead of zero. Direct assignment of the literal 'x to the same int correctly yields zero, indicating inconsistent handling of 4-state to 2-state conversions.
2. Verilog Feature: SystemVerilog 2-state integral type (int) and implicit conversion from 4-state values (including unknown 'x) to 2-state; function return value semantics for uninitialized function return.
3. Phase Analysis: VVP Runtime Execution. The issue appears in runtime evaluation of function call results and assignment, where the necessary 4-state to 2-state cast is missing or incorrectly applied for function return values, unlike the literal assignment path which is handled correctly.

### Testcase (Verilog)
```verilog
module top;
    function int bla();
    endfunction

    int x;

    initial begin
        x = bla(); // function returns uninitialized value (effectively 'x)
        $display("x = %0d", x); // observed: prints 'x; expected: 0
    end
endmodule
```

### Affected_Files (C/C++)
[]