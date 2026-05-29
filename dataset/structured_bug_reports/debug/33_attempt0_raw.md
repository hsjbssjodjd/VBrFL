### Summary
Incorrect simulation of multi-dimensional array indexing: the most significant bit of a variable index is ignored, causing aliasing between addresses.

### Description
1. Observed Behavior:
   - When indexing a two-dimensional unpacked reg array with a 4-bit variable (e.g., a = 4'd7 and a = 4'd15), Icarus Verilog treats these distinct indices as the same location. Reads and writes to mem[a][b] with a=15 alias to the location for a=7, as if the MSB of the index were dropped. This results in incorrect “old” values being read and unexpected overwriting between addresses that should be distinct.

2. Verilog Feature:
   - Unpacked multi-dimensional arrays (e.g., reg [3:0] mem [0:15][0:15]) indexed by variable-width vectors.

3. Phase Analysis:
   - Elaboration: The bug most likely occurs during elaboration/code generation of indexing expressions for multi-dimensional arrays, where the computed index width for the first dimension is incorrectly truncated (dropping the MSB). Parsing is fine, and runtime simply follows the generated indexing behavior.

### Testcase (Verilog)
```verilog
module top;
    reg [3:0] mem [0:15][0:15];
    reg [3:0] a;

    initial begin
        a = 4'd7;   mem[a][0] = 4'd1;
        a = 4'd15;  mem[a][0] = 4'd2;

        a = 4'd7;   $display("mem[7][0]=%0d",  mem[a][0]);   // Expected: 1
        a = 4'd15;  $display("mem[15][0]=%0d", mem[a][0]);   // Expected: 2
    end
endmodule
```

### Affected_Files (C/C++)
[]