### Summary
Incorrect simulation behavior caused by GCC’s -fmerge-cond-motion optimization, which allows code motion that breaks Verilog named-block disable (and fork) semantics.

### Description
1. Observed Behavior: A test relying on disable semantics fails unless compiled with -fno-merge-cond-motion. Specifically, assignments that should be skipped after a disable of a named block (and similarly in forked contexts) are executed, setting failure flags. Adding a $display statement prevents the problematic motion/merge and the test passes.
2. Verilog Feature: Named block disable (disable block) inside a for loop with wait synchronization; broader context indicates forked block disable is also affected.
3. Phase Analysis: RTL Optimization. The issue arises from optimization/conditional motion during code generation/compilation (GCC -fmerge-cond-motion and Verilator’s MergeCond pass), not from parsing or elaboration.

### Testcase (Verilog)
```verilog
module top;
    bit loop_fail;
    bit fred, abort;
    integer loop_cntr;

    initial begin
        loop_fail = 0;
        fred = 0;
        abort = 1;
        #1 fred = 1;
        #5 $finish;
    end

    initial begin
        begin: configloop
            for (loop_cntr = 0; loop_cntr < 3; loop_cntr = loop_cntr + 1) begin
                wait (fred);
                if (abort) begin
                    disable configloop;
                end
                // This assignment must not execute if the block is disabled.
                loop_fail = 1;
            end
        end
        if (loop_fail) $error("disable configloop failed");
    end
endmodule
```

### Affected_Files (C/C++)
[]