### Summary
Verilator triggers an internal compiler error when compiling a SystemVerilog queue sum with a 'with' clause that casts item types (int'(item)).

### Description
- Observed Behavior: Compilation fails with an internal error: "Module/etc never assigned a symbol entry?" originating from V3LinkDot.cpp:397 when using myqueue.sum() with (int'(item)). The failure also occurs without queues, suggesting a broader issue with type casting inside a 'with' clause.
- Verilog Feature: SystemVerilog array reduction method sum() with a 'with' clause, specifically casting the iteration variable using int'(item) on a queue (byte myqueue[$]).
- Phase Analysis: Elaboration/semantic analysis phase (name/method resolution), as indicated by the error in V3LinkDot.cpp (link-dot resolution pass), not during parsing or runtime.

### Testcase (Verilog)
```verilog
module top;
    byte myqueue[$] = {2, -1, 127};
    int total;
    initial begin
        total = myqueue.sum() with (int'(item));
        $display("%0d", total);
    end
endmodule
```

### Affected_Files (C/C++)
["V3LinkDot.cpp"]