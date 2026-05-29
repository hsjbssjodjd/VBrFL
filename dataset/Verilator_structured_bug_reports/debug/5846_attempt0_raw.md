### Summary
Verilator crashes during elaboration when processing a SystemVerilog interface instantiation, with an internal error stating that an interface scope name must contain a dot.

### Description
- Observed Behavior: The compiler aborts with an internal error: "Expected an interface scope name to have at least one dot," originating from V3TraceDecl.cpp:439, and mentions a dynamic scope instance like 'jtag_master::__VDynScope_76'. The error is triggered at the line instantiating an interface: "jtag_master jtag ();".
- Verilog Feature: SystemVerilog interface instantiation.
- Phase Analysis: Elaboration phase (post-parsing internal pass related to trace declaration handling), not parsing or runtime.

### Testcase (Verilog)
```verilog
interface jtag_master;
    logic tck;
endinterface

module top;
    jtag_master jtag();
endmodule
```

### Affected_Files (C/C++)
["V3TraceDecl.cpp"]