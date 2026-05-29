### Summary
Enabling coverage line tracing with --coverage and --trace-coverage on a module using always_comb triggers false ALWCOMBORDER and UNOPTFLAT warnings in Verilator.

### Description
1. Observed Behavior:
   - When compiling with coverage enabled (--coverage and --trace-coverage), Verilator emits:
     - %Warning-ALWCOMBORDER: Always_comb variable driven after use for an auto-generated coverage variable (e.g., vlCoverageLineTrace_imply__6_block).
     - %Warning-UNOPTFLAT: Signal unoptimizable due to detected circular combinational logic on the same auto-generated variable.
   - Verilator then exits due to the warnings being treated as errors.
   - The warnings only appear when coverage trace instrumentation is enabled; without coverage, compilation and simulation proceed without warnings.

2. Verilog Feature:
   - SystemVerilog always_comb construct.
   - Interaction with Verilator’s coverage/trace instrumentation for line coverage.

3. Phase Analysis:
   - RTL Optimization: The issue arises from instrumentation and scheduling within the always_comb block during the optimization/lint scheduling pass, leading to a false use-after-assign and combinational loop on the generated coverage variable.

### Testcase (Verilog)
```verilog
module dut(input logic p, input logic q, output logic r);
  always_comb begin
    r = p | q;
  end
endmodule

module top;
  logic p, q, r;
  dut u(.p(p), .q(q), .r(r));
endmodule
```

### Affected_Files (C/C++)
[]