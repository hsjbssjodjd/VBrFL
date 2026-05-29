### Summary
Verilator incorrectly treats local variables in inlined automatic functions as static (persisting across calls) instead of reinitializing them on each call, leading to incorrect simulation results.

### Description
1. Observed Behavior:
   - Local variables declared in a function marked automatic, or in a block scope within a loop, persist their values across calls/iterations as if they had static lifetime.
   - Example: A local queue int q[$]; inside an automatic function accumulates elements across calls, so q.size() returns 1 on the first call, then 2 on the second, etc., instead of consistently returning 1.
   - Similar persistence is observed for other local types (e.g., scalar int, struct fields) within automatic scope. Other simulators (QuestaSim, VCS, Xcelium) correctly reinitialize locals per call/iteration.

2. Verilog Feature:
   - SystemVerilog automatic functions and automatic block-scoped local variables (e.g., dynamic arrays/queues, scalars, structs).
   - Specifically involves behavior of function automatic and local variable lifetime per IEEE 1800 LRM.

3. Phase Analysis:
   - RTL Optimization: Likely due to Verilator’s inlining and loop unrolling losing the automatic scope semantics, causing locals to become shared/stateful across calls. This points to an issue during inlining/code generation rather than parsing or runtime.

### Testcase (Verilog)
```verilog
module top;
    function automatic int f();
        int q[$];
        q.push_back(0);
        return q.size();
    endfunction

    initial begin
        $display("f() call 1 -> %0d", f());  // Expected: 1
        $display("f() call 2 -> %0d", f());  // Expected: 1; Observed in Verilator: 2
        $finish;
    end
endmodule
```

### Affected_Files (C/C++)
["Vt_func_automatic__main.cpp", "verilated.cpp", "verilated_threads.cpp", "Vt_func_automatic__ALL.cpp"]