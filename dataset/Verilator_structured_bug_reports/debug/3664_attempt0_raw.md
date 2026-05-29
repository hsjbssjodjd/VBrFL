### Summary
Waveform dump fails when using Verilator 5.001 with --binary and --trace-fst, because tracing requires a C++ call (Verilated::traceEverOn(true)) that cannot be provided without a custom main.

### Description
1. Observed Behavior: Running the generated binary aborts with:
   - Warning: "$dumpvar ignored as not proceeded by $dumpfile"
   - Error: "Turning on wave traces requires Verilated::traceEverOn(true) call before time 0." followed by abort. This occurs despite building with --trace-fst and attempting to initiate tracing via Verilog $dumpfile/$dumpvars in an initial block.
2. Verilog Feature: Use of waveform dump system tasks ($dumpfile, $dumpvars) within an initial block to generate FST traces.
3. Phase Analysis: VVP Runtime Execution. The failure occurs at simulation runtime when the design attempts to enable tracing, due to the requirement for a prior C++ runtime call that is not possible with the --binary flow.

### Testcase (Verilog)
```verilog
module top;
    initial begin
        $dumpfile("test.fst");
        $dumpvars;
        #1 $finish;
    end
endmodule
```

### Affected_Files (C/C++)
["verilated.cpp", "verilated_fst_c.cpp", "verilated_timing.cpp", "Vtcb_tb__ALL.cpp", "Vtcb_tb.cpp"]