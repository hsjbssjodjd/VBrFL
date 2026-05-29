### Summary
Verilator reports an unsupported static cast when casting to a typedef that uses a parameterized type with array dimensions, even when the source and destination types are identical.

### Description
1. Observed Behavior: The compiler emits an error “Unsupported: static cast to 'data_t[7:0]' from 'data_t[7:0]'” when performing a static cast using a typedef that is defined from a parameterized type with an array dimension. The cast is effectively a no-op (same source and destination type) but is still rejected as unsupported.
2. Verilog Feature: SystemVerilog parameterized type (parameter type), typedef of an array based on that type, and static type casting using the typedef (in_data_t'(expr)).
3. Phase Analysis: Elaboration phase (type resolution/type checking and cast handling after parsing).

### Testcase (Verilog)
```verilog
module top
#(
    parameter type data_t = logic
)
(
    input data_t[7:0] in_data
);
    typedef data_t[7:0] in_data_t;

    in_data_t out_data;
    always_comb out_data = in_data_t'(in_data);
endmodule
```

### Affected_Files (C/C++)
[]