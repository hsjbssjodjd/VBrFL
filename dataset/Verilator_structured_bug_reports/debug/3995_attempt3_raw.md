### Summary
Verilator fails to resolve a class method referenced in a field initializer when the class inherits from another class, causing a compile-time “function not found” error.

### Description
1. Observed Behavior: Compilation fails with the error “Can't find definition of task/function: 'get_1'” when a class field initializer calls a method that is declared later in the same class, but only when the class extends another class. Removing inheritance or declaring the method before the field initializer avoids the error.
2. Verilog Feature: SystemVerilog classes with inheritance (extends), class member initialization, and method lookup within class scope.
3. Phase Analysis: Elaboration (name resolution/symbol table linkage of class members during processing of field initializers).

### Testcase (Verilog)
```verilog
class Foo;
endclass

class Bar extends Foo;
    int m_field = get_1();

    function int get_1();
        return 1;
    endfunction
endclass

module issue_3995_tb;
    initial begin
        Bar b = new();
        $display("m_field=%0d", b.m_field);
    end
endmodule
```

### Affected_Files (C/C++)
[]