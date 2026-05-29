### Summary
When running with the --timing coroutines option, Verilator produces an incorrect VCD waveform where some signal value changes are not recorded, despite the simulation displaying the correct values.

### Description
1. Observed Behavior: The simulation prints correct values (e.g., rst=0, varB=1), but the VCD waveform shows rst and varB remaining unchanged throughout the run. Removing any one of several blocking assignments in the same time step makes the VCD correct, indicating a runtime tracing/scheduling bug. A warning about a duplicate dump at t=0 is shown but appears unrelated to the incorrect signal tracing.
2. Verilog Feature: SystemVerilog testbench constructs including $dumpfile, $dumpvars, $display, $finish, blocking assignments within an always block, and procedural delays (#) for timing.
3. Phase Analysis: VVP Runtime Execution. The issue is most likely in the simulation runtime/timing scheduler (coroutines mode) affecting VCD event generation rather than parsing or elaboration.

### Testcase (Verilog)
```verilog
module bug_tb;
    localparam CLOCK_HALF_PERIOD = 5;
    localparam CLOCK_CYCLE = 10;

    logic rst, clk;
    logic varA, varB, varC, varD;

    initial begin
        $dumpfile("SimLog.vcd");
        $dumpvars(0, bug_tb);
    end

    always #CLOCK_HALF_PERIOD clk = ~clk;

    always begin
        rst = 1;
        clk = 0;
        varA = 0;
        varC = 0;
        varB = 0;
        varD = 0;

        #CLOCK_CYCLE;
        rst = 0;
        varB = 1;

        $display("rst: %0d, varB: %0d", rst, varB);

        #CLOCK_CYCLE;
        $finish;
    end
endmodule
```

### Affected_Files (C/C++)
[]