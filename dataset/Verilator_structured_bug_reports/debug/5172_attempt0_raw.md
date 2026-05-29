### Summary
Enabling Verilator’s table optimization causes generated C++ code to fail compilation when the optimized variable is of real type due to a narrowing conversion in the const pool.

### Description
- Observed Behavior: The generated C++ file (e.g., Vtest__ConstPool_0.cpp) contains const pool initializers with type QData (unsigned 64-bit) but values are emitted as double literals (e.g., 1.0), leading to a compiler error about narrowing conversion from double to unsigned long ([-Wnarrowing]). This prevents building the Verilated executable with default arguments.
- Verilog Feature: Case statement assigning real constants to a real-typed variable.
- Phase Analysis: RTL Optimization (code generation). The bug arises during Verilator’s table optimization and const pool emission in the generated C++ code, not during parsing, elaboration, or runtime execution.

### Testcase (Verilog)
```verilog
module top;
    reg [1:0] sel;
    real r;
    always @(sel) begin
        case (sel)
            2'd0: r = 0.0;
            2'd1: r = 1.0;
            2'd2: r = 2.0;
            2'd3: r = 3.0;
        endcase
    end
    initial begin
        sel = 0;
        $write("", r); // ensure 'r' is used
    end
endmodule
```

### Affected_Files (C/C++)
["Vtest__ConstPool_0.cpp"]