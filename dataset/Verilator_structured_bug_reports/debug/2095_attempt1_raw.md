### Summary
The compiler reports a “missing hierarchical signal” error when a module definition is missing, instead of correctly reporting the missing module definition.

### Description
1. Observed Behavior: When code includes a hierarchical dotted reference to an internal signal of an instantiated module whose definition file is missing, the tool reports that the referenced signal cannot be found. The correct and more informative error should indicate that the referenced module definition is missing. Only after removing the hierarchical dotted references does the tool report the missing module definition, indicating incorrect diagnostic prioritization.
2. Verilog Feature: Hierarchical (dotted) cross-module reference to an internal signal (e.g., inst.signal) and module instantiation with a missing module definition.
3. Phase Analysis: Elaboration (instance resolution and hierarchical name binding). The issue arises during module linking and hierarchical name resolution, not during parsing or runtime.

### Testcase (Verilog)
```verilog
module issue_2095_tb;
    // Instantiation of a missing module 'child'
    child u();

    // Hierarchical dotted reference into the missing module
    wire w;
    assign w = u.internal_signal;
endmodule
```

### Affected_Files (C/C++)
[]