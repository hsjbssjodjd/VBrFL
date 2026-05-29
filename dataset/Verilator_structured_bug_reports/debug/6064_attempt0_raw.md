### Summary
The V3DfgPeephole optimization pass duplicates CONCAT-related nodes during the PUSH_SEL_THROUGH_COND transformation, causing an internal AST/IR size explosion.

### Description
1. Observed Behavior: During the V3DfgPeephole pass (specifically the PUSH_SEL_THROUGH_COND optimization), nodes are duplicated, leading to an AST/IR blow-up rather than a crash. The author suspects double-visits of CONCAT nodes, despite the worklist logic appearing correct. A “good” run (with the pass disabled) avoids the blow-up.
2. Verilog Feature: The issue involves the conditional operator (?:) applied to vectors, combined with concatenation ({...}) and part-selects (e.g., [i+3:i], [3:2], [1:0]). The original testcase also uses a generate-for loop to assign slices from a CONCAT of two part-selects.
3. Phase Analysis: RTL Optimization (Verilator’s V3DfgPeephole data-flow graph peephole optimization phase).

### Testcase (Verilog)
```verilog
module top(input  [3:0] in,
           output [3:0] out);
  reg cond[0:3];

  wire [3:0] a0 = in;
  wire [3:0] a1 = cond[0] ? 4'h2 : a0;
  wire [3:0] a2 = cond[1] ? 4'h1 : a1;
  wire [3:0] rf = cond[2] ? 4'h8 : a2;

  wire [3:0] tmp;
  assign tmp[3:0] = {rf[1:0], rf[3:2]}; // CONCAT of two part-selects
  assign out = tmp;
endmodule
```

### Affected_Files (C/C++)
[]