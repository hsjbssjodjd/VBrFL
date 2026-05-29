### Summary
The compiler allows invalid port redeclarations and mismatched port/signal types in (System)Verilog modules and tasks, which should be rejected per the language rules.

### Description
1. Observed Behavior: The compiler accepts separate signal declarations that illegally redeclare previously defined ports, and it fails to enforce matching packed dimensions between port and signal declarations. This includes:
   - Non-ANSI task ports being redeclared multiple times if a prior signal of the same name exists.
   - Non-ANSI module input ports with explicit data types (but no net type) being redeclared as signals.
   - ANSI-style ports with implicit data types being redeclared as variables.
   - Scalar task ports being paired with vector signal declarations.
   These cases should emit errors but are currently allowed or downgraded to warnings in some tests.
2. Verilog Feature: SystemVerilog port declarations (ANSI and non-ANSI), separation of port direction from signal declaration, explicit vs. implicit net/data types, tasks/functions and modules, and packed dimension consistency between port and signal.
3. Phase Analysis: Elaboration — symbol/port binding and semantic checks over PWire objects are performed during elaboration, where invalid redeclarations should be detected using port_set_ and net_set_ flags.

### Testcase (Verilog)
```verilog
module M(output [1:0] x);
  reg [1:0] x;  // Invalid: redeclaration of ANSI port with implicit data type
endmodule
```

### Affected_Files (C/C++)
[]