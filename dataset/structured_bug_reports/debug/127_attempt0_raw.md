### Summary
Icarus Verilog produces incorrect simulation values when a module port is connected with a mismatched width, differing from NCV/VCS behavior.

### Description
1. Observed Behavior: When an instance connects an actual signal that is narrower than the formal port width, Icarus Verilog emits a warning and continues simulation, but the resulting values differ from NCV/VCS. Specifically, the extra (unconnected) formal port bits are not treated the same; NCV/VCS leave them as high-impedance (Z), while Icarus appears to drive them as zeros (or otherwise resolves them differently), leading to different output patterns.
2. Verilog Feature: Module instantiation with port width mismatch (formal port wider than actual connection) and the handling of unconnected port bits (expected to be Z for input ports).
3. Phase Analysis: Elaboration. The incorrect behavior arises during instance port binding and width resolution, where unconnected bits of a widened formal port should be elaborated as Z-driven (unconnected) nets but are instead resolved incorrectly, propagating to runtime behavior.

### Testcase (Verilog)
```verilog
module dut(input [3:0] a, output [3:0] y);
  assign y = a;
endmodule

module top;
  reg  [1:0] s;
  wire [3:0] y;

  // Formal port 'a' is 4 bits, actual 's' is 2 bits.
  // The upper two bits of 'a' should be unconnected => Z in NCV/VCS.
  dut u(.a(s), .y(y));

  initial begin
    s = 2'b01;
    #1 $display("%b", y); // Expected: zz01; Icarus may print 0001 (or otherwise differ).
    $finish;
  end
endmodule
```

### Affected_Files (C/C++)
[]