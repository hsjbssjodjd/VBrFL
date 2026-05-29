### Summary
Verilator falsely reports an INFINITELOOP warning for a forever loop that contains a blocking SystemVerilog mailbox.get() call, which should prevent zero-time spinning.

### Description
- Observed Behavior: Verilator emits a %Warning-INFINITELOOP for a forever loop even though the loop body contains mailbox.get(), a blocking task call that will wait for data and thus does not create a zero-delay infinite loop.
- Verilog Feature: SystemVerilog class-based testbench constructs, mailbox (mailbox#get/put), blocking task call within a forever loop, task execution, and fork/join_none.
- Phase Analysis: The issue occurs during Elaboration (static linting/analysis), where Verilator analyzes control flow to detect infinite loops and incorrectly flags this case.

### Testcase (Verilog)
```verilog
module issue_4323_tb;
  mailbox #(int) mbx = new(1);
  int v;

  task run();
    forever mbx.get(v);
  endtask

  initial begin
    fork
      run();
    join_none
    mbx.put(42);
    #1 $finish;
  end
endmodule
```

### Affected_Files (C/C++)
[]