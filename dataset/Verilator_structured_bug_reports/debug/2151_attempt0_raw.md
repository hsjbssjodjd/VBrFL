### Summary
In multithreaded simulations, coverage counters intermittently fail to increment, causing some coverage events to be lost; this does not occur in single-threaded runs.

### Description
1. Observed Behavior: When running simulations with multiple threads, coverage events are occasionally not recorded, resulting in missing increments in coverage counters. The same tests run single-threaded do not exhibit lost coverage increments.
2. Verilog Feature: Tool-generated coverage instrumentation (e.g., SystemVerilog cover statements or automatic statement/branch/toggle coverage).
3. Phase Analysis: VVP Runtime Execution (simulation runtime), likely due to a race condition in concurrent updates to shared coverage counters.

### Testcase (Verilog)
```verilog
module sub(input logic clk, input logic en);
    cover property (@(posedge clk) en);
endmodule

module top;
    logic clk = 0;
    logic en1 = 1;
    logic en2 = 1;

    always #1 clk = ~clk;

    sub u1(.clk(clk), .en(en1));
    sub u2(.clk(clk), .en(en2));

    initial begin
        #100 $finish;
    end
endmodule
```

### Affected_Files (C/C++)
[]