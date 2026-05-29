### Summary
The compiler generates a no-op AstExtend (extending N bits to N bits), which triggers a DFG assertion and causes a compile-time crash.

### Description
1. Observed Behavior: An assertion in the DFG peephole optimization pass fails due to an AstExtend node that does not change width (extension from N bits to N bits). This results in a compiler crash during Verilator's optimization pipeline.
2. Verilog Feature: SystemVerilog packed array indexing and selection, specifically selecting a byte from a packed array using a variable index (e.g., reg [127:1][7:0] array; selected = array[index];).
3. Phase Analysis: RTL Optimization. The issue arises during width/selection processing (V3WidthSel) and subsequent DFG peephole optimization (V3DfgPeephole), not during parsing or runtime.

### Testcase (Verilog)
```verilog
module top(input wire clk);

  reg [127:1][7:0] array;
  reg [6:0] index = 0;

  wire logic [7:0] selected = array[index];

  always @(posedge clk) begin
    index <= index + 1;
    $display(selected);
  end

endmodule
```

### Affected_Files (C/C++)
["src/V3DfgPeephole.cpp", "src/V3WidthSel.cpp"]