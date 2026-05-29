### Summary
Verilator erroneously rejects use of the SystemVerilog 'this' keyword in a class property initialization (member default value), reporting it as used outside a class.

### Description
- Observed Behavior: When linting SystemVerilog code where a class property is initialized with a call to new(...) passing 'this' as an argument, Verilator emits the error: "'this' used outside class (IEEE 1800-2017 8.11)". Other simulators accept this code, and the usage is valid per the standard.
- Verilog Feature: SystemVerilog classes, interface classes, the 'implements' clause, class property default initialization (member initialization), constructor calls, and the 'this' keyword within class scope.
- Phase Analysis: Parsing/Semantic Analysis. The error arises during the frontend’s syntactic/semantic checks for 'this' usage within class scope, specifically in evaluating expressions used for property default initializers.

### Testcase (Verilog)
```verilog
module issue_4710_tb;
    interface class MyIfc;
    endclass

    class MyClass;
        MyIfc user;
        function new(MyIfc u);
            user = u;
        endfunction
    endclass

    class Testcase implements MyIfc;
        MyClass obj = new(this);
    endclass

    initial begin
        Testcase t = new();
    end
endmodule
```

### Affected_Files (C/C++)
[]