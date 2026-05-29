### Summary
VVP crashes during VCD dumping when a module contains a real-valued parameter, due to incorrect VPI value format handling for real types.

### Description
- Observed Behavior: The simulation aborts with an assertion failure in vvp, reporting "Format 1 not implemented for getting real values" and failing in vpi_priv.cc at vpip_real_get_value. This occurs during VCD dumping.
- Verilog Feature: Real-valued parameters (e.g., parameter real baz = 3.14 or an untyped parameter initialized with a real literal).
- Phase Analysis: VVP Runtime Execution.

### Testcase (Verilog)
```verilog
module top;
    parameter real P = 3.14;
    initial begin
        $dumpfile("dump.vcd");
        $dumpvars(0, top);
    end
endmodule
```

### Affected_Files (C/C++)
["vpi_priv.cc"]