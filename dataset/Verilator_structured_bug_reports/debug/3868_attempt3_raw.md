### Summary
Verilator incorrectly reports an error when a non-abstract subclass constructor calls its abstract base class constructor via super.new.

### Description
1. Observed Behavior: The compiler emits the error "Illegal to call 'new' using an abstract virtual class (IEEE 1800-2017 8.21)" when a subclass constructor calls super.new where the base class is abstract. According to the standard, this indirect call is legal when originating from a non-abstract subclass constructor.
2. Verilog Feature: SystemVerilog class inheritance using an abstract virtual class and constructor chaining via super.new in a non-abstract subclass.
3. Phase Analysis: Elaboration (semantic checking during compilation).

### Testcase (Verilog)
```verilog
virtual class foo;
    function new(); endfunction
endclass

class bar extends foo;
    function new();
        super.new();
    endfunction
endclass

module issue_3868_tb;
    initial begin
        bar b = new();
    end
endmodule
```

### Affected_Files (C/C++)
[]