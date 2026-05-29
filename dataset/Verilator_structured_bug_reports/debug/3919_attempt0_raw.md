### Summary
VPI iteration returns read-only handles for internal signals, so VPI writes do not remap to their actual drivers, preventing signal updates and causing cocotb tests to hang.

### Description
1. Observed Behavior: When iterating over the design hierarchy via VPI, the simulator returns different handles than those obtained via vpi_handle_by_name. The iteration-provided handles are read-only, causing cocotb (after calling dir() and caching those handles) to be unable to update signals with vpi_put_value, leading to tests that wait indefinitely for signal changes.
2. Verilog Feature: VPI access to nets/regs and hierarchical objects, specifically handling of internal signals driven by continuous assignments and ports, and the semantics of vpi_handle_by_name versus iteration-derived handles.
3. Phase Analysis: VVP Runtime Execution

### Testcase (Verilog)
```verilog
module dut(output wire sig);
    reg driver;
    assign sig = driver; // Writing to 'sig' via VPI should remap to 'driver'
endmodule

module top;
    wire o;
    dut u(.sig(o));
endmodule
```

### Affected_Files (C/C++)
[]