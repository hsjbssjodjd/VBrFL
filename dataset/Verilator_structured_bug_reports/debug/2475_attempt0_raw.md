### Summary
Connecting SystemVerilog interface array ports with opposite range directions fails to reverse element order, leading to incorrect elaboration of port-to-array mapping.

### Description
1. Observed Behavior: When a child module declares an interface array port using low-to-high indexing (e.g., [0:2]) and it is connected to a parent module’s interface array using high-to-low indexing (e.g., [2:0]), the elements within the child module are mapped in the same numeric order (0→0, 1→1, 2→2) instead of being reversed (0→2, 1→1, 2→0) as expected. This causes a simulation-synthesis mismatch (Vivado reverses the order).
2. Verilog Feature: SystemVerilog interface arrays and port connections with differing range directions (low:high vs high:low).
3. Phase Analysis: Elaboration — the issue arises during port connection resolution and array index mapping, not during parsing or runtime execution.

### Testcase (Verilog)
```verilog
interface intf;
    int index;
endinterface

module subm (intf y[0:2]);
    initial begin
        // Expected: y[0].index=2, y[1].index=1, y[2].index=0
        // Observed (bug): y[0].index=0, y[1].index=1, y[2].index=2
        if (y[0].index != 2 || y[1].index != 1 || y[2].index != 0) begin
            $error("Interface array order not reversed: %0d %0d %0d",
                   y[0].index, y[1].index, y[2].index);
        end
    end
endmodule

module top;
    intf test_intf[2:0]();  // high-to-low

    initial begin
        test_intf[2].index = 2;
        test_intf[1].index = 1;
        test_intf[0].index = 0;
    end

    subm u (.y(test_intf)); // connect to low-to-high port
endmodule
```

### Affected_Files (C/C++)
[]