### Summary
Verilator crashes at simulation runtime with a null pointer dereference when evaluating an indexed class handle’s field on the left-hand side of an assignment.

### Description
1. Observed Behavior: During simulation with --verilated-debug, Verilator aborts with “Null pointer dereferenced” at the line containing an assignment of the form inst[i].field_val = 1. The logs show this occurs during initial evaluation after a class constructor (cls::new) and reset (_ctor_var_reset), indicating the LHS access dereferences a null object handle.
2. Verilog Feature: SystemVerilog classes and arrays of class handles, specifically field access on the LHS via an indexed class handle (inst[i].field_val).
3. Phase Analysis: VVP Runtime Execution (i.e., simulation runtime in the generated code), specifically during eval_initial.

### Testcase (Verilog)
```verilog
class C;
    int field_val;
    function new(); endfunction
endclass

module top;
    C inst[2];
    int i;
    initial begin
        i = 0;
        inst[i] = new();
        inst[i].field_val = 1;
    end
endmodule
```

### Affected_Files (C/C++)
[]