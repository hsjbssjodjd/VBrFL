### Summary
Calling a void SystemVerilog function as a standalone statement inside an always_comb block fails to contribute to the inferred sensitivity list and causes an assertion crash in the compiler.

### Description
1. Observed Behavior: During compilation, a warning reports that the always_comb process has no sensitivities, followed by a compiler assertion failure: "ivl: ../net_scope.cc:500: const NetTaskDef* NetScope::task_def() const: Assertion `type_ == TASK' failed." Removing the void function call and using direct assignments inside the always_comb block avoids the issue.
2. Verilog Feature: SystemVerilog always_comb block with a void function (function void) invoked as a standalone statement inside the block.
3. Phase Analysis: Elaboration. The failure occurs in the ivl compiler stage while building the netlist/sensitivity information (not during VVP runtime), indicated by the ivl assertion and sensitivity inference warning.

### Testcase (Verilog)
```verilog
module top;
    logic [3:0] counter, counter_next;

    always_comb begin
        do_update; // void function called as a statement
    end

    function void do_update;
        counter_next = counter + 1;
    endfunction
endmodule
```

### Affected_Files (C/C++)
["net_scope.cc"]