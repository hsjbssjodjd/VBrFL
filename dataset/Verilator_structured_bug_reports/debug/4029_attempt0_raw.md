### Summary
The --report-unoptflat DOT output for UNOPTFLAT warnings lacks signal names and locations, showing only generic node labels, making it hard to identify circular combinational loops.

### Description
- Observed Behavior: When using --report-unoptflat to diagnose a %Warning-UNOPTFLAT (circular combinational loop), the generated .dot graph contains nodes labeled only as n0..n7 with identical labels (e.g., c1), without signal names or line numbers. This obscures where the loop exists in the source RTL.
- Verilog Feature: Continuous combinational logic (continuous assign statements) forming a combinational feedback loop.
- Phase Analysis: RTL Optimization (dataflow/flattening analysis and reporting).

### Testcase (Verilog)
```verilog
module top(input wire in, output wire out);
    wire n0, n1, n2, n3, n4, n5, n6, n7;

    assign n0 = n1 & in;
    assign n1 = n2;
    assign n2 = n3;
    assign n3 = n4;
    assign n4 = n5;
    assign n5 = n6;
    assign n6 = n7;
    assign n7 = n0;  // circular combinational loop

    assign out = n0;
endmodule
```

### Affected_Files (C/C++)
[]