### Summary
A commit adding support for pattern assignment to dynamic arrays causes a severe performance regression in Verilator’s V3Width pass, leading to extremely slow compilation due to excessive recursion on AstConcat nodes.

### Description
- Observed Behavior: Upgrading from Verilator 4.028 to 4.200+ causes the V3Width pass to run dramatically slower (from ~3 seconds to ~2100 seconds). Profiling shows most time spent in WidthVisitor::visit(AstConcat*), specifically in userIterateAndNext and iterateCheckSizedSelf, due to added recursive traversal that explodes when many AstConcat nodes are present. Reverting commit c1e8337 restores normal performance without functional changes.
- Verilog Feature: SystemVerilog assignment pattern to dynamic arrays, with heavy use of concatenation expressions (nested {}).
- Phase Analysis: RTL Optimization (compile-time width inference in V3Width).

### Testcase (Verilog)
```verilog
module top;
    bit [31:0] da[];
    initial begin
        da = new[2];
        // Pattern assignment to a dynamic array with nested concatenations
        da = '{
            { {8'hAA, 8'hBB}, {8'hCC, 8'hDD} },
            { {8'h11, 8'h22}, {8'h33, 8'h44} }
        };
    end
endmodule
```

### Affected_Files (C/C++)
[]