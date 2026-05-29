### Summary
Verilator compilation hangs when resolving a hierarchical (XMR) call to a function declared inside a named generate block.

### Description
1. Observed Behavior: The compiler enters an infinite loop during symbol resolution, repeatedly searching for a hierarchical function (e.g., block__DOT__set) and logging SymFind -> NONE without progressing. The process hangs and never completes.
2. Verilog Feature: Cross-module hierarchical reference (XMR) to a function declared inside nested named generate blocks (genblk).
3. Phase Analysis: Elaboration/Name Resolution phase (symbol linking of dotted hierarchical references), specifically within V3LinkDot and symbol table lookup.

### Testcase (Verilog)
```verilog
module subtest;
  generate
    if (1) begin : block
      begin : block
        function integer set;
          input integer v;
          begin
            set = v + 1;
          end
        endfunction
      end
    end
  endgenerate
endmodule

module issue_3391_tb;
  subtest u();
  integer res;
  initial begin
    res = u.block.block.set(42);
    $display("res=%0d", res);
    $finish;
  end
endmodule
```

### Affected_Files (C/C++)
["V3LinkDot.cpp", "V3SymTable.h"]