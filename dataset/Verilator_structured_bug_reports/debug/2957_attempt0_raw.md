### Summary
Verilator fails to compile a recursive automatic function, incorrectly classifying the function identifier as a variable and emitting a misleading error.

### Description
1. Observed Behavior: Verilator emits the error “Found definition of 'log2_f' as a VAR but expected a task/function” when compiling code that contains a recursive function calling itself, and aborts compilation.
2. Verilog Feature: SystemVerilog automatic recursive function (self-call within a function body).
3. Phase Analysis: Parsing (symbol resolution/name classification during parsing).

### Testcase (Verilog)
```verilog
module fred;
    function automatic int log2_f(int a);
        if (a == 1)
            return 0;
        else
            return log2_f(a/2) + 1;
    endfunction
endmodule
```

### Affected_Files (C/C++)
[]