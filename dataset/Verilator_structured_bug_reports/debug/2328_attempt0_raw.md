### Summary
Verilator fails to handle SystemVerilog struct pattern assignments that use data type keys, leading to a parse/compilation error for code like ms = '{ int:0, int:1 }.

### Description
1. Observed Behavior: The sv-tests case tests/chapter-5/5.10-structures.sv fails because Verilator does not support pattern members keyed by data types within struct pattern assignments. Code using patterns like '{ int:0, int:1 } is rejected or not interpreted correctly.
2. Verilog Feature: SystemVerilog struct pattern assignment using type-based keys (e.g., assigning values to all members of a given type within a struct using 'type:value' syntax).
3. Phase Analysis: Parsing. The issue is indicated by references to grammar (verilog.y) and patternKey rules, suggesting the parser and AST construction do not recognize or correctly build nodes for type-keyed pattern assignments.

### Testcase (Verilog)
```verilog
module top;
    typedef struct {
        int x;
        int y;
    } S;

    S ms;

    initial begin
        ms = '{ int:0, int:1 };
    end
endmodule
```

### Affected_Files (C/C++)
[]