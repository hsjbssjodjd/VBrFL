### Summary
Verilator reports an internal compilation error when a foreach loop over an associative array is placed inside a task.

### Description
1. Observed Behavior: Compilation fails with an internal error "No scope for var" originating from V3Task.cpp:127, pointing to the foreach iterator variable inside a task.
2. Verilog Feature: SystemVerilog associative array and a foreach loop iterator used within a task.
3. Phase Analysis: Elaboration phase during compilation (task processing), not parsing or runtime.

### Testcase (Verilog)
```verilog
module top;
    int map[int];
    task disp();
        foreach (map[key]) $display("key: %0d", key);
    endtask
    initial begin
        map[0] = 1;
        disp();
    end
endmodule
```

### Affected_Files (C/C++)
["V3Task.cpp"]