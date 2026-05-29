### Summary
VPI iteration with vpi_iterate(vpiModule, NULL) fails to return the top module when the module contains only a SystemVerilog interface instance.

### Description
1. Observed Behavior: Calling vpi_iterate(vpiModule, NULL) returns no module handles for a design where the top module’s only content is a SystemVerilog interface instance. Adding any additional declaration (e.g., a logic variable) makes the module discoverable via VPI. Other simulators (e.g., Questa, Icarus) correctly return the top module without needing extra declarations.
2. Verilog Feature: SystemVerilog interface instantiation inside a module, and VPI iteration over vpiModule.
3. Phase Analysis: Elaboration. The issue appears to stem from design hierarchy/VPI object construction or pruning during elaboration, causing modules with only interface content to be omitted from the VPI module list.

### Testcase (Verilog)
```verilog
interface ifc;
    logic a;
endinterface

module top;
    ifc i();
endmodule
```

### Affected_Files (C/C++)
[]