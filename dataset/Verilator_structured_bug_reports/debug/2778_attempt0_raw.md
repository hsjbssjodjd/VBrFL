### Summary
Verilator’s VPI simulation-time callbacks (except cbAfterDelay) are incorrectly treated as repeating and ignore the cb_data time field, instead of being one-time callbacks scheduled at the specified time.

### Description
1. Observed Behavior: When registering VPI simulation-time callbacks such as cbReadWriteSynch, Verilator ignores the cb_data_p->time field and invokes the callback repeatedly on subsequent time steps, rather than executing it once at the specified simulation time.
2. Verilog Feature: VPI callback mechanism per IEEE 1800-2017 section 38.36.2, specifically simulation time callbacks like cbReadWriteSynch (excluding cbAfterDelay).
3. Phase Analysis: VVP Runtime Execution

### Testcase (Verilog)
```verilog
module top;
    reg a;
    initial begin
        a = 0;
        repeat (10) begin
            #1 a = ~a;
            #0; // create scheduling regions within the same time slot
        end
        $finish;
    end
endmodule
```

### Affected_Files (C/C++)
[]