### Summary
Verilator crashes with a segmentation fault during simulation due to a heap-use-after-free in fork coroutine handling.

### Description
1. Observed Behavior: Running the Verilator-generated binary crashes with a segmentation fault after printing a couple of “idx” lines, while the same test runs to completion under Icarus Verilog.
2. Verilog Feature: SystemVerilog fork/join_none launched from an automatic task, where a forked process references an automatic local variable after the task returns (coroutine-like behavior).
3. Phase Analysis: VVP Runtime Execution (simulation runtime of the generated model), not parsing or elaboration.

### Testcase (Verilog)
```verilog
module top;
    initial begin
        for (int k = 0; k < 20; k++) begin
            do_task(k);
            #1;
        end
        $finish;
    end

    task automatic do_task(input int x);
        int idx;
        idx = x;
        // Fork a thread that uses an automatic variable after the task may return
        fork
            begin
                #0; // schedule after returning from the task
                $display("idx %10d", idx);
            end
        join_none
        // Task returns immediately; forked thread continues and uses idx
    endtask
endmodule
```

### Affected_Files (C/C++)
[]