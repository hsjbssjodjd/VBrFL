### Summary
Verilator crashes with an internal error when compiling a SystemVerilog class constructor that calls super.new, due to a missing data type on a NEW node.

### Description
1. Observed Behavior:
   - Compilation intermittently aborts with an internal error:
     "V3Broken.cpp:186: No dtype on node with hasDType(): NEW 'new'", pointing to a super.new(name) call in a class constructor.
   - The logs show activity in width and constant folding passes (V3Width::widthCommit, V3Const::constifyAllLive) before the crash, and the tool aborts under --debug.

2. Verilog Feature:
   - SystemVerilog class-based OOP:
     - Class inheritance
     - Constructor methods (new)
     - Calling the base class constructor via super.new
     - Code organized within a package

3. Phase Analysis:
   - RTL Optimization: The error occurs after parsing, during internal optimization/analysis passes (width computation and constant propagation), as indicated by V3Width and V3Const logging, and V3Broken reporting the missing dtype on a NEW AST node.

4. You do not need to include reproduction steps.

### Testcase (Verilog)
```verilog
package p;
  class base;
    function new(string name = "");
    endfunction
  endclass

  class child extends base;
    function new(string name = "");
      super.new(name);
    endfunction
  endclass
endpackage

module issue_4147_tb;
  import p::*;
  initial begin
    child c;
    c = new("test");
  end
endmodule
```

### Affected_Files (C/C++)
["V3Ast.cpp", "V3Width.cpp", "V3Const.cpp", "V3Broken.cpp", "V3StatsReport.cpp"]