### Summary
On Verilator v5 master, an internal optimization (V3DfgDfgToAst) fails to remove undriven sources, causing a regression compared to v4.

### Description
1. Observed Behavior: A design that previously compiled under Verilator v4 now exhibits a regression on v5 master where undriven sources are not eliminated by the optimizer, leading to incorrect handling of internal signals (e.g., undriven nets remaining in the transformed AST/DFG). The issue was isolated to a specific module from BaseJump STL used by BlackParrot.
2. Verilog Feature: The problem involves parameterized generate-for loops, multi-dimensional packed arrays of wires, variable part-selects using +:, concatenations, and parameter calculations with $clog2. The pattern selectively drives only certain bits of wide, multi-dimensional vectors across generate levels, leaving other bits undriven, which should be pruned by the optimizer.
3. Phase Analysis: RTL Optimization (mid-end transformation), specifically during the DFG-to-AST conversion/cleanup pass, not parsing or runtime execution.

### Testcase (Verilog)
```verilog
module bsg_encode_one_hot #(parameter width_p=8)
(
  input  [width_p-1:0] i,
  output [$clog2(width_p)-1:0] addr_o
);

  localparam levels_lp = $clog2(width_p);
  localparam aligned_width_lp = 1 << $clog2(width_p);

  genvar level;
  genvar segment;

  wire [levels_lp:0][aligned_width_lp-1:0] addr;
  wire [levels_lp:0][aligned_width_lp-1:0] v;

  assign v   [0] = i << (aligned_width_lp - width_p);
  assign addr[0] = '0;

  for (level = 1; level < levels_lp+1; level=level+1) begin : rof
    localparam segments_lp = 2**(levels_lp-level);
    localparam segment_slot_lp = aligned_width_lp/segments_lp;
    localparam segment_width_lp = level;

    for (segment = 0; segment < segments_lp; segment=segment+1) begin : rof1
      wire [1:0] vs = {
        v[level-1][segment*segment_slot_lp+(segment_slot_lp >> 1)],
        v[level-1][segment*segment_slot_lp]
      };

      assign v[level][segment*segment_slot_lp] = |vs;

      if (level == 1)
        assign addr[level][(segment*segment_slot_lp)+:segment_width_lp] = { vs[0] };
      else begin : fi
        assign addr[level][(segment*segment_slot_lp)+:segment_width_lp]
          = { vs[0],
              addr[level-1][segment*segment_slot_lp+:segment_width_lp-1]
              | addr[level-1][segment*segment_slot_lp+(segment_slot_lp >> 1)+:segment_width_lp-1]
            };
      end
    end
  end

  assign addr_o = addr[levels_lp][$clog2(width_p)-1:0];

endmodule
```

### Affected_Files (C/C++)
[]