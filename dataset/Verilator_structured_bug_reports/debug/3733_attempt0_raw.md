### Summary
Verilator crashes with an internal error when elaborating a while loop containing a break followed by an event timing control.

### Description
1. Observed Behavior: Running Verilator with --debug and --timing on the provided design aborts with an internal error indicating a “Broken link in node” associated with a break statement, showing a JUMPGO/JUMPLABEL/JUMPBLOCK chain and pointing to V3Broken.cpp:172 and V3AstNodes.cpp:1604. The tool dumps AST trees and aborts under --debug.
2. Verilog Feature: A break statement inside a while loop that also contains an event timing control (@(negedge clk)) in the same loop body.
3. Phase Analysis: Elaboration. The error arises during Verilator’s AST/control-flow transformation pass (not during parsing or runtime), as indicated by the V3Ast/V3Broken pass messages and the “Option --verilate: Start Verilation” log prior to the crash.

### Testcase (Verilog)
```verilog
module top;
  logic clk = 0;
  logic out = 1;

  always #5 clk = ~clk;

  initial begin
    while (1) begin
      if (out) begin
        break;
      end
      @(negedge clk);
    end
    $finish;
  end
endmodule
```

### Affected_Files (C/C++)
["Verilator.cpp", "V3Ast.cpp", "V3Broken.cpp", "V3AstNodes.cpp", "V3StatsReport.cpp"]