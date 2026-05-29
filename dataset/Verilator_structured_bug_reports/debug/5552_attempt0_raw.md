### Summary
Passing a package-typed struct literal to a parameter causes an internal error during width elaboration.

### Description
1. Observed Behavior: Verilator emits an internal error “Adding to non-empty, non-list op1” at V3Ast.cpp:418 while processing a PATTERN node. This occurs in WidthVisitor::visit(AstPin*) during a call to patternp->childDTypep(setDtp), where the node already has an m_op1p (a REFDTYPE), leading to the assertion.
2. Verilog Feature: SystemVerilog package typedef of a packed struct, with a struct literal cast (type’{ ... }) used in a named parameter connection (e.g., .struct_param(Some_pkg::struct_t'{ ... })).
3. Phase Analysis: Elaboration phase (specifically width/type propagation via WidthVisitor), not parsing or runtime execution.

### Testcase (Verilog)
```verilog
package Some_pkg;
  typedef struct packed {
    logic [3:0] a;
    logic       b;
  } struct_t;
endpackage

module child #(parameter Some_pkg::struct_t struct_param = '{a:4'h0, b:1'b0})();
endmodule

module top;
  import Some_pkg::*;
  child #(
    .struct_param(Some_pkg::struct_t'{
      a: 4'hA,
      b: 1'b1
    })
  ) u ();
endmodule
```

### Affected_Files (C/C++)
["V3Ast.cpp"]