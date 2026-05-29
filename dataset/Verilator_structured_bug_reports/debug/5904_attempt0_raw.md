### Summary
Verilator triggers an internal error (“Malformed LHS in NBA”) when compiling a non-blocking assignment to a bit-select indexed by $size within an event-controlled task.

### Description
1. Observed Behavior: The compiler aborts with an internal error message “Malformed LHS in NBA” pointing to V3Delayed.cpp:351 when encountering a non-blocking assignment whose left-hand side is a bit-select expression. The error occurs during compilation and references file locations in the source.
2. Verilog Feature: SystemVerilog non-blocking assignment (<=) to a bit-select of a task output argument, where the index is computed using the $size system function. The assignment is inside a task with an event control (@(posedge tck)) and is invoked through an interface.
3. Phase Analysis: The failure occurs during RTL optimization/transform passes (specifically in the V3Delayed stage), not during parsing or runtime.

### Testcase (Verilog)
```verilog
interface jtag_master;
    logic tck;
    logic tdo;
    task cycle_dr(output logic [31:0] data_o, input logic [31:0] data_i);
        @(posedge tck) data_o[$size(data_i)-1] <= tdo;
    endtask
endinterface

module top;
    jtag_master j();
    bit [31:0] id;
    initial j.cycle_dr(id, '0);
endmodule
```

### Affected_Files (C/C++)
["V3Delayed.cpp"]