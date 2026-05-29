### Summary
Elaboration-time severity task formatting mishandles the "%%" escape, printing "%%" instead of a literal "%" during elaboration.

### Description
1. Observed Behavior: When calling $info with a format string containing "%%" at elaboration time (e.g., at module scope), Verilator outputs "%%" instead of the expected single "%" character. The same call inside an initial block (runtime) correctly outputs a single "%".
2. Verilog Feature: Severity system tasks with format strings ($info, similarly $warning/$error/$fatal) used at elaboration time.
3. Phase Analysis: Elaboration. The incorrect behavior occurs when processing elaboration-time severity tasks, not during parsing or runtime simulation.

### Testcase (Verilog)
```verilog
module top;
    $info("%%");
endmodule
```

### Affected_Files (C/C++)
[]