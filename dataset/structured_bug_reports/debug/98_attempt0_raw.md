### Summary
Compiling a SystemVerilog class that extends another class triggers an elaboration-time assertion failure, causing a core dump.

### Description
1. Observed Behavior: The compiler aborts with an assertion failure and core dump when elaborating a derived SystemVerilog class. The error reported is an assertion in elab_scope.cc at line 503 while scoping the derived class (“class test extends object;”).
2. Verilog Feature: SystemVerilog class inheritance (extends), class constructors (new), and calls to super.new in the derived class.
3. Phase Analysis: Elaboration. The failure occurs during scope resolution/elaboration of the derived class, not during parsing or runtime.

### Testcase (Verilog)
```verilog
class Base;
    function new();
    endfunction
endclass

class Derived extends Base;
    function new();
        super.new();
    endfunction
endclass

module top;
    Derived d;
    initial begin
        d = new();
    end
endmodule
```

### Affected_Files (C/C++)
["elab_scope.cc"]