### Summary
Verilator triggers an internal error during elaboration when resolving the scope of a local automatic variable declared in a fork..join_none block and referenced within a concurrent block.

### Description
1. Observed Behavior: Compilation fails with an internal error: "Can't locate varref scope" originating from V3Scope.cpp, when referencing a local variable declared inside a fork..join_none construct. The error message indicates failure to resolve the variable reference scope for the variable k.
2. Verilog Feature: SystemVerilog fork..join_none with an automatic local variable declaration inside the fork block and its use within a concurrent begin..end block.
3. Phase Analysis: Elaboration (scope/variable resolution). Parsing succeeds, and the failure occurs during scope handling in the compiler prior to simulation/runtime.

### Testcase (Verilog)
```verilog
module top;
    initial begin
        int i = 1;
        fork
            automatic int k = i;
            begin
                $display("[%0t] start %0d", $time, k);
            end
        join_none
    end
endmodule
```

### Affected_Files (C/C++)
["V3Scope.cpp"]