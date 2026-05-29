### Summary
Icarus Verilog crashes when a SystemVerilog class in one package extends a class defined in another package.

### Description
1. Observed Behavior: Compiling the design with iverilog -g2012 results in a segmentation fault in the ivl compiler stage. The crash does not occur if both classes are defined within the same package.
2. Verilog Feature: SystemVerilog packages, class inheritance across packages, and import declarations; the base class is declared as a virtual class.
3. Phase Analysis: Elaboration/Compilation (ivl stage). The preprocessor (ivlpp) completes successfully, and the crash occurs in the ivl compiler before VVP runtime execution.

### Testcase (Verilog)
```verilog
package p1;
  virtual class base;
  endclass
endpackage

package p2;
  import p1::*;
  class sub extends base;
  endclass
endpackage

module issue_437_tb;
  import p1::*;
  import p2::*;
  sub s;
  initial begin
    s = new();
    $display("OK");
    $finish;
  end
endmodule
```

### Affected_Files (C/C++)
[]