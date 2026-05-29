### Summary
Verilator incorrectly reports a "Multiple top level modules" (MULTITOP) warning when a SystemVerilog bind statement targets an instance name within a module, misinterpreting the instance as a top-level module.

### Description
1. Observed Behavior:
- When compiling a design that uses a SystemVerilog bind to attach an interface to an instance (e.g., `bind s_inst hex2ram_if ...` inside a module), Verilator emits a MULTITOP warning naming both the actual top module and the instance name as top-level modules (e.g., 't' and 's_inst').
- It also emits an IMPLICIT signal warning for a signal used in the bind port connection (e.g., 'reset'), indicating it is evaluating the bind in the wrong scope, likely as if at top level.
- The run fails due to warnings being treated as errors in the regression environment, though the core issue is the incorrect MULTITOP detection and scope handling of the bind.

2. Verilog Feature:
- SystemVerilog bind construct binding an interface to an instance name within a module scope: `bind <inst_name> <interface> <inst> (...);`

3. Phase Analysis:
- Elaboration phase: The issue arises during hierarchy resolution/top module detection and bind target resolution. Parsing succeeds, but the binder/top discovery misinterprets the instance target as a new top module and evaluates port expressions in the wrong scope.

### Testcase (Verilog)
```verilog
interface hex2ram_if(input bit trigger);
endinterface

module s(input bit reset);
endmodule

module testharness_ext(input bit reset);
    s s_inst(.reset(reset));
    bind s_inst hex2ram_if i_hex2ram (.trigger(!reset));
endmodule

module issue_4438_tb;
    bit reset;
    testharness_ext th(.reset(reset));
endmodule
```

### Affected_Files (C/C++)
[]