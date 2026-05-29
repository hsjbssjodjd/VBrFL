### Summary
Verilator crashes with an internal “Node has no type” error when a non-top module accesses a class field and that module is instantiated by a top-level module.

### Description
1. Observed Behavior: Compilation fails with an internal error: “Node has no type” originating from V3Width.cpp, pointing at the assignment expression “t = c.t” within the instantiated module (reported as “In instance VTop.foo”). The error disappears if the module containing the class field access is compiled as the top-level (i.e., when the wrapper top module is removed).
2. Verilog Feature: SystemVerilog class declaration and member access (class variable within a module, dynamic allocation via new, and reading a class field c.t).
3. Phase Analysis: RTL Optimization (width/type inference in the V3Width pass) during elaboration; not a parsing issue.
4. 

### Testcase (Verilog)
```verilog
class C;
    int t;
endclass

module M;
    C c;
    initial begin
        int t;
        c = new;
        t = c.t;
    end
endmodule

module Top;
    M u;
endmodule
```

### Affected_Files (C/C++)
["V3Width.cpp"]