### Summary
The compiler crashes with an assertion failure when compiling a SystemVerilog class constructor that calls super.new() in a derived class.

### Description
1. Observed Behavior: Compilation aborts with an internal assertion: "assert: PFunction.cc:47: failed assertion statement_" pointing to the source line with super.new(). This is a compiler crash rather than a user-facing syntax error.
2. Verilog Feature: SystemVerilog object-oriented programming with classes, inheritance, and constructor chaining using super.new() inside a derived class constructor.
3. Phase Analysis: Parsing phase (front-end compilation) likely fails while processing function/constructor bodies within classes, triggering an assertion in PFunction.cc.

### Testcase (Verilog)
```verilog
package p;
  class A;
    function new();
    endfunction
  endclass

  class B extends A;
    function new();
      super.new();
    endfunction
  endclass
endpackage

module issue_387_tb;
  import p::*;
  initial begin
    B b = new();
  end
endmodule
```

### Affected_Files (C/C++)
["PFunction.cc"]