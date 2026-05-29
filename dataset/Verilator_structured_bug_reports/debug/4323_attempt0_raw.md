### Summary
Verilator falsely reports an INFINITELOOP warning for a forever loop that contains a blocking SystemVerilog mailbox.get() call, which should prevent zero-time spinning.

### Description
- Observed Behavior: Verilator emits a %Warning-INFINITELOOP for a forever loop even though the loop body contains mailbox.get(), a blocking task call that will wait for data and thus does not create a zero-delay infinite loop.
- Verilog Feature: SystemVerilog class-based testbench constructs, mailbox (mailbox#get/put), blocking task call within a forever loop, task execution, and fork/join_none.
- Phase Analysis: The issue occurs during Elaboration (static linting/analysis), where Verilator analyzes control flow to detect infinite loops and incorrectly flags this case.

### Testcase (Verilog)
```verilog
class B;
  mailbox #(int) mbx;
  int v;
  function new();
    mbx = new(1);
  endfunction
  task run();
    forever begin
      mbx.get(v); // blocking; should prevent zero-time infinite loop
    end
  endtask
endclass

module top;
  B b;
  initial begin
    b = new();
    fork
      b.run();
    join_none
    b.mbx.put(42);
    #1 $finish;
  end
endmodule
```

### Affected_Files (C/C++)
[]