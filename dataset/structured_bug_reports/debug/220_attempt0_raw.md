### Summary
SystemVerilog explicit cast with sized type fails to provide context-determined width to an expression, producing an incorrect result during simulation.

### Description
1. Observed Behavior: Assigning r5 = logic[4:0]'(3'd7 + 3'd6) yields 5 (00101) instead of the expected 13 (01101). Performing the same addition first into a 5-bit variable and then assigning to r5 produces the correct value 13.
2. Verilog Feature: SystemVerilog explicit cast with sized type (logic[4:0]'(...)) and context-determined expression width for arithmetic operations (+).
3. Phase Analysis: Elaboration. The bug arises from incorrect width/type propagation for expressions within an explicit cast, causing the '+' operation to be evaluated in a self-determined (3-bit) context instead of the cast’s context (5-bit). This is a compile-time/elaboration semantic issue rather than parsing or runtime execution.

### Testcase (Verilog)
```verilog
module top;
    logic [4:0] r;
    initial begin
        r = logic[4:0]'(3'd7 + 3'd6);
        $display("r = %b, %0d", r, r);
        $finish;
    end
endmodule
```

### Affected_Files (C/C++)
[]