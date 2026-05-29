### Summary
Verilator generates VCD traces using the non-standard type keyword “struct” for SystemVerilog structs, causing downstream tools (e.g., Cadence) to report a VCD syntax error.

### Description
1. Observed Behavior: A VCD file produced by Verilator (v4.110) is rejected by Cadence tools with a syntax error at a specific line. The issue arises because the VCD contains a declaration using the keyword “struct,” which is not part of the standard VCD type set, leading to parsing failures in compliant VCD readers.
2. Verilog Feature: SystemVerilog packed struct signals being dumped to VCD.
3. Phase Analysis: VVP Runtime Execution (VCD generation during simulation output), not parsing or elaboration.

### Testcase (Verilog)
```verilog
module top;
    typedef struct packed {
        logic [3:0] a;
        logic [3:0] b;
    } my_t;

    my_t s;

    initial begin
        $dumpfile("test.vcd");
        $dumpvars(0, top);
        s.a = 4'h1;
        s.b = 4'h2;
        #1 s.a = 4'h3;
        #1 s.b = 4'h4;
    end
endmodule
```

### Affected_Files (C/C++)
[]