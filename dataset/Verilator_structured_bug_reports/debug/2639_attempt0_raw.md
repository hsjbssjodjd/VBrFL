### Summary
Verilator reports a compilation error when a function uses a parameter/localparam initialized with a complex aggregate for an unpacked array, indicating unsupported “parameters in functions with complex assign.”

### Description
1. Observed Behavior: Verilator fails with the error “Unsupported: Parameters in functions with complex assign,” pointing to the declaration of a localparam that initializes a multidimensional unpacked array using an aggregate literal. Compilation stops with this error.
2. Verilog Feature: SystemVerilog localparam/parameter representing a multidimensional unpacked array initialized via an aggregate literal ('{ ... }), referenced inside a function (including indexing and comparisons).
3. Phase Analysis: Elaboration. The syntax is valid and parsed, but the compiler rejects this construct during elaboration due to unsupported handling of parameters within functions when the parameter has a complex aggregate initializer.
4. Additional Notes: The function iterates over the array and uses its values for range checks, which triggers the unsupported condition in Verilator.

### Testcase (Verilog)
```verilog
module top;
    function automatic int foo(input int x);
        localparam int MAP [2][3] = '{ '{0, 10, 20}, '{5, 15, 25} };
        int result = -1;
        for (int i = 0; i < 3; i++) begin
            if (x >= MAP[0][i] && x <= MAP[1][i]) result = i;
        end
        return result;
    endfunction

    initial begin
        int r = foo(12);
        $display("r=%0d", r);
    end
endmodule
```

### Affected_Files (C/C++)
[]