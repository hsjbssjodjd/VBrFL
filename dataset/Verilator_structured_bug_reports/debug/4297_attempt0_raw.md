### Summary
Suspendable (timing-controlled) procedures are not considered by the C++ file-splitting pass, causing a single huge generated file; attempting to split them naively leads to invalid coroutine C++ code.

### Description
1. Observed Behavior:
   - When an initial block calls many tasks containing timing controls (e.g., delays), Verilator generates a very large single C++ file (multi-MB), resulting in excessive compile times.
   - The scheduler (V3Sched::orderSequentially) outlines suspendable procedures into separate functions but never invokes splitCheck on these outlined functions, so they are never split across multiple output files.
   - If splitCheck is manually applied to the outlined suspendable function, Verilator emits multiple smaller C++ files, but the C++ won’t compile:
     - A function declared to return a coroutine type (VlCoroutine) has no return, indicating it no longer contains coroutine constructs after splitting.
     - Another function contains co_await but is not a coroutine (void return), causing “unable to find the promise type for this coroutine.”
   - Root cause: Splitting/outlined suspendable regions breaks coroutine context — the function with co_await must return a coroutine type, and the caller must be structured appropriately.

2. Verilog Feature:
   - Tasks with timing controls (e.g., #delays, waits) invoked from an initial block, i.e., suspendable procedures that require coroutine code generation.

3. Phase Analysis:
   - Elaboration (scheduling/ outlining and C++ code generation). The issue arises during scheduling and code emission, not during parsing or runtime.

4. Additional Notes:
   - The errors observed after adding splitCheck suggest that suspendable outline/splitting needs coroutine-aware handling: preserving coroutine-return signatures and ensuring co_await remains in a coroutine function.

### Testcase (Verilog)
```verilog
module top;
    // Two suspendable tasks (contain timing controls)
    task t1; begin #1; end endtask
    task t2; begin #2; end endtask

    // Initial block that calls suspendable tasks
    initial begin
        t1();
        t2();
    end
endmodule
```

### Affected_Files (C/C++)
["src/V3Sched.cpp", "Vt_coroutine_split___024root__DepSet_h18267415__0.cpp"]