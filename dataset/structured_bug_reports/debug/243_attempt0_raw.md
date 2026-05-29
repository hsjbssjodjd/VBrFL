### Summary
Icarus Verilog’s vvp runtime crashes with an assertion failure in array.cc when handling a SystemVerilog unpacked array of packed 2-state bit vectors indexed by a variable.

### Description
1. Observed Behavior:
   - Running the compiled simulation with vvp aborts with: “vvp: array.cc:906: void compile_var2_array(...): Assertion `0' failed.” followed by a core dump.

2. Verilog Feature:
   - SystemVerilog 2-state types (bit, int).
   - Unpacked array of packed elements: bit [11:0] testvector[2047:0].
   - Variable indexing into the unpacked array (testvector[i]) and assigning to a concatenation of 1-bit variables.
   - Usage of $readmemb with an unpacked array of 2-state packed vectors.

3. Phase Analysis:
   - The failure occurs during VVP Runtime Execution (the vvp code generator/runtime asserts while compiling/handling the variable-indexed array reference).

### Testcase (Verilog)
```verilog
module top;
  bit [3:0] mem [0:1];  // unpacked array of packed 2-state elements
  bit a, b, c, d;
  integer i;
  initial begin
    mem[0] = 4'b1010;
    mem[1] = 4'b0101;
    i = 0;
    {a, b, c, d} = mem[i];  // variable index into unpacked array of packed bits
  end
endmodule
```

### Affected_Files (C/C++)
["array.cc"]