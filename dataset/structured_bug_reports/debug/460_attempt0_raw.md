### Summary
The Icarus Verilog compiler crashes during elaboration when handling a SystemVerilog dynamic array declared as "reg []" and initialized with the "new" operator.

### Description
1. Observed Behavior: The compiler aborts with an assertion failure: "ivl: eval_object.c:34: darray_new: Assertion `ivl_type_packed_dimensions(element_type) == 1' failed." This occurs when a dynamic array of type "reg" is allocated using "new[3]".
2. Verilog Feature: SystemVerilog dynamic array declaration using "reg []" and the "new" allocation operator.
3. Phase Analysis: Elaboration. The crash happens in the compiler (ivl) during handling of dynamic array instantiation, not at VVP runtime.

### Testcase (Verilog)
```verilog
module top;
    reg b[];
    initial begin
        b = new[3];
    end
endmodule
```

### Affected_Files (C/C++)
["eval_object.c"]