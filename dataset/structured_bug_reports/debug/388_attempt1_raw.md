### Summary
SystemVerilog class method calls without the implicit "this." prefix are incorrectly rejected, with the compiler treating them as unknown task enables.

### Description
1. Observed Behavior: The compiler reports “Enable of unknown task `print`” when a class method is called inside another method using just the method name (implicit this). Adding the "this." prefix (this.print()) makes it compile successfully.
2. Verilog Feature: SystemVerilog classes with inheritance and method calls, specifically implicit "this" method invocation within a class method (constructor/new).
3. Phase Analysis: Elaboration (name resolution/semantic analysis). The parser accepts the syntax, but the front-end incorrectly resolves the unqualified method name as a task enable instead of a method call on the implicit "this".

### Testcase (Verilog)
```verilog
package p;
  class A;
    int x;
    function void print();
      x = x + 1;
    endfunction
  endclass

  class B extends A;
    function new();
      print(); // should resolve to this.print()
    endfunction
  endclass
endpackage

module issue_388_tb;
  import p::*;
  B b;
  initial begin
    b = new();
    b.print();
    $finish;
  end
endmodule
```

### Affected_Files (C/C++)
[]