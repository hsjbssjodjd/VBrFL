### Summary
Using a SystemVerilog queue pop_front() with a void cast inside an if-statement lints cleanly but generates invalid C++ code, causing a compile error.

### Description
1. Observed Behavior: Verilator accepts the code during lint but emits C++ that fails to compile with an “expected ‘;’ before ‘}’ token” error, indicating a missing semicolon after a queue pop_front() call when wrapped in a void cast.
2. Verilog Feature: SystemVerilog queues and the void cast applied to a queue method call, specifically void'(some_queue.pop_front()) within a procedural block and if-statement.
3. Phase Analysis: Elaboration (C++ code emission stage), where Verilator translates the SystemVerilog into C++ and produces malformed output.

### Testcase (Verilog)
```verilog
module top;
    reg clk;
    int some_queue[$];

    always @(posedge clk) begin
        if (some_queue.size()) begin
            void'(some_queue.pop_front());
        end
    end
endmodule
```

### Affected_Files (C/C++)
["Vblahblah__DepSet_h311ab79c__0.cpp"]