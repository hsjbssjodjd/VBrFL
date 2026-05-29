### Summary
Verilator incorrectly merges module instances that differ only by the bit-width of a parameter value, leading to incorrect specialization and $bits results during simulation.

### Description
1. Observed Behavior:
   - Two instances of the same module that supply parameter values with the same numeric value but different bit-widths (e.g., 3'b010 vs 2'b10) are treated as identical. As a result, they share the same specialization, and the reported $bits(param) and displayed parameter value are incorrect for at least one instance.

2. Verilog Feature:
   - SystemVerilog module parameterization with sized numeric literals, untyped parameters, and use of $bits on a parameter.

3. Phase Analysis:
   - Elaboration: The issue most likely arises from the module-parameter specialization/caching key during elaboration that ignores the width of sized literals, conflating instances based on bit-agnostic values.

### Testcase (Verilog)
```verilog
module top;
  socket #(3'b000) s0();
  socket #(3'b010) s1();
  socket #(2'b10)  s2();
  socket #(2'b11)  s3();
  initial $finish;
endmodule

module socket #(addr) ();
  initial $display("bits %0d, addr %b", $bits(addr), addr);
endmodule
```

### Affected_Files (C/C++)
[]