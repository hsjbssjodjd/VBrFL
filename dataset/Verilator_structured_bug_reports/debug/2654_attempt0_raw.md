### Summary
Verilator fails to resolve access to inherited (non-overridden) member variables in SystemVerilog classes, causing compilation errors when reading or writing base-class fields from a derived-class instance, while inherited methods work.

### Description
- Observed Behavior: Accessing a variable declared in a base class through a derived class instance fails (read and likely write), resulting in a name resolution/compilation error. In contrast, calling an inherited method from the same base class works correctly.
- Verilog Feature: SystemVerilog class inheritance and member variable access (name lookup across class hierarchy).
- Phase Analysis: Elaboration (scope resolution/name binding within class hierarchies handled by V3Scope; parsing succeeds, issue arises during symbol lookup in the AST visitors).

### Testcase (Verilog)
```verilog
module top;
    class Base;
        int a;
        function new();
            a = 42;
        endfunction
        function int get_a();
            return a;
        endfunction
    endclass

    class Derived extends Base;
        int b;
    endclass

    initial begin
        Derived d = new();
        // Access to inherited variable should be legal:
        $display("a=%0d", d.a);
        // Inherited method typically works:
        $display("get_a()=%0d", d.get_a());
    end
endmodule
```

### Affected_Files (C/C++)
["src/V3Scope.cpp"]