### Summary
Verilator incorrectly raises Error-ASSIGNIN when a SystemVerilog function is called using explicit named argument mapping with an output argument.

### Description
1. Observed Behavior: Compiling a SystemVerilog design that calls a function with explicit named arguments results in an Error-ASSIGNIN. The error appears when binding the function’s output argument to a variable via named mapping (e.g., .w_out(b)), despite the code being legal SystemVerilog.
2. Verilog Feature: SystemVerilog functions with void return type and output/input arguments, invoked using explicit named argument mapping inside an always_comb block.
3. Phase Analysis: Elaboration/semantic checking phase. The syntax is valid, and the error arises from argument direction/binding semantics rather than parsing or runtime execution.

### Testcase (Verilog)
```verilog
module top;
    logic a, b;

    function automatic void inv(
        input  logic w_in,
        output logic w_out
    );
        w_out = ~w_in;
    endfunction

    always_comb begin
        inv(.w_out(b), .w_in(a));
    end
endmodule
```

### Affected_Files (C/C++)
[]