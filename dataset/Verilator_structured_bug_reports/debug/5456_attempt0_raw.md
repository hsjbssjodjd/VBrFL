### Summary
Verilator reports a compile-time lifetime analysis error when a repeat loop is used inside a fork-join_any block.

### Description
1. Observed Behavior: During compilation, Verilator emits an LIFETIME error: "Invalid reference: Process might outlive variable `__Vrepeat0`" when a repeat statement is placed inside a fork-join_any block. The same structure works if the repeat is replaced with a for loop or if join_any is not used. This indicates a false-positive or mishandled lifetime analysis for the synthetic variable created by repeat within fork-join_any.
2. Verilog Feature: SystemVerilog fork-join_any with a repeat procedural loop and event control within initial blocks.
3. Phase Analysis: Elaboration/Static Lifetime Analysis during compilation (not parsing or runtime).

### Testcase (Verilog)
```verilog
module top;
  bit clk;

  // Simple clock
  always #1 clk = ~clk;

  initial begin
    fork
      begin
        forever @(posedge clk);
      end
      begin
        repeat (10) @(posedge clk);
      end
    join_any
    $finish;
  end
endmodule
```

### Affected_Files (C/C++)
[]