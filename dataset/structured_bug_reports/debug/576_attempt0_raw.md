### Summary
Icarus Verilog crashes with an assertion failure during compilation when a void function invoked by an always_comb block calls the system function $clog2.

### Description
1. Observed Behavior:
   - Compiling a SystemVerilog module where an always_comb block invokes a void function that calls $clog2 causes an assertion failure:
     - ivl: net_scope.cc:502: const NetTaskDef* NetScope::task_def() const: Assertion `type_ == TASK' failed.
   - A warning about the always_comb process having no sensitivities may also be emitted.
   - Directly calling $clog2 inside an always_comb block only produces a warning and does not crash; replacing always_comb with always or initial also avoids the crash.

2. Verilog Feature:
   - SystemVerilog always_comb procedural block.
   - A user-defined void function invoked as a statement from always_comb.
   - The system function $clog2 used inside that function (constant expression context).

3. Phase Analysis:
   - Elaboration: The crash occurs in the ivl compilation/elaboration phase (not during parsing or VVP runtime), as indicated by the assertion in net_scope.cc within the ivl stage after ivlpp preprocessing.

### Testcase (Verilog)
```verilog
module test;
    function void fun;
        $clog2(1);
    endfunction
    always_comb fun();
endmodule
```

### Affected_Files (C/C++)
["net_scope.cc"]