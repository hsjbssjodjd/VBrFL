### Summary
Verilator incorrectly reports a duplicate declaration when the same static variable name is used in different named blocks within a function, failing to honor block-local scoping.

### Description
1. Observed Behavior: Compiling a function that contains two named begin-end blocks, each declaring a static variable with the same name, produces a compile-time error: “Duplicate declaration of signal,” with both declarations mapped under the function scope (e.g., test.do_stuff__Vstatic__some_int) rather than being scoped to their respective named blocks.
2. Verilog Feature: SystemVerilog function with named sequential blocks (begin: label ... end) and block-scoped static variable declarations (static int).
3. Phase Analysis: Elaboration (symbol table/name resolution). The parser accepts the syntax, and the error arises when creating/assigning scopes for static variables, indicating an elaboration scoping bug.

### Testcase (Verilog)
```verilog
module top;
  function void do_stuff;
    begin: block0
      static int some_int;
    end
    begin: block1
      static int some_int;
    end
  endfunction
endmodule
```

### Affected_Files (C/C++)
[]