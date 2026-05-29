### Summary
Verilator incorrectly treats interface signals with a declared (but unused) clocking block as if they have conflicting drivers, causing assignments to be ignored and falsely reporting BLKANDNBLK; removing the clocking block restores correct behavior.

### Description
- Observed Behavior:
  - When a SystemVerilog interface contains a clocking block, assignments (both blocking and nonblocking) to interface signals appear to be ignored during simulation; the signals do not update as expected.
  - Verilator also emits a BLKANDNBLK error claiming both blocking and nonblocking assignments to the same variable, where the supposed blocking source is derived from the clocking block’s output declaration, despite the clocking block never being used.
  - Commenting out the clocking block makes the design behave correctly (the assignment is observed and the simulation reaches $finish) and removes the warning.

- Verilog Feature:
  - SystemVerilog interface with a clocking block (clocking ... endclocking) that declares outputs for interface signals.
  - Hierarchical assignment to interface member signals (e.g., ifc.s <= 1).
  - Nonblocking assignment semantics and clocking block direction/aliasing.

- Phase Analysis:
  - Elaboration: Most likely a lowering/aliasing issue in elaboration where the clocking block’s output declarations are turned into drivers/aliases for the underlying interface variables, incorrectly causing:
    - A false BLKANDNBLK detection (as if there is a blocking driver from the clocking block).
    - A net driver/connectivity issue that prevents user assignments from taking effect at runtime.

### Testcase (Verilog)
```verilog
module top;
  logic clk = 0;
  always #1 clk = ~clk;

  Ifc ifc(clk);
  logic started = 0;

  always @(posedge clk) begin
    if (!started) begin
      started <= 1;
      ifc.s <= 1;
    end else begin
      if (ifc.s !== 1) begin
        $display("TEST FAIL: assignment to interface signal ignored");
        $stop;
      end else begin
        $display("PASS");
        $finish;
      end
    end
  end
endmodule

interface Ifc(input logic clk);
  logic s;
  clocking cb @(posedge clk);
    output s;  // Declaring this (even unused) triggers the issue
  endclocking
endinterface
```

### Affected_Files (C/C++)
[]