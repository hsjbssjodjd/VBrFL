### Summary
The thread pool is incorrectly tied to each model instead of the shared simulation context, causing contention and inefficiency when multiple models run in the same process.

### Description
1. Observed Behavior: In multi-model simulations, each model owns its own thread pool. When one model executes, worker threads from the other model(s) spin-wait, causing unnecessary CPU contention and reduced performance. Additionally, a model requiring more worker threads (“wider model”) cannot run on a smaller thread pool because worker indices are compiled into the model.
2. Verilog Feature: This issue is not tied to a specific Verilog construct; it concerns multi-model simulation runtime behavior (multiple top-level models in one process).
3. Phase Analysis: VVP Runtime Execution (runtime execution/simulation phase; for Verilator this corresponds to the C++ runtime).

### Testcase (Verilog)
```verilog
module top_a;
    // Simple model A
    initial begin
        repeat (10) #1;
    end
endmodule

module top_b;
    // Simple model B
    initial begin
        repeat (10) #1;
    end
endmodule
```

### Affected_Files (C/C++)
[]