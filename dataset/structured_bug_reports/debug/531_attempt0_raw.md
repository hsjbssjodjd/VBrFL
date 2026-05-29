### Summary
Icarus Verilog crashes with an assertion failure when constant-evaluating a function that performs out-of-bounds bit/part-selects.

### Description
1. Observed Behavior: Running iverilog with default options on a module that forces constant evaluation of a function containing out-of-bounds bit/part-selects results in an assertion failure (compiler crash). Other simulators only warn and continue simulation correctly.
2. Verilog Feature: Function definition with bit-select and part-select assignments, and constant evaluation via a localparam initialized from a function call.
3. Phase Analysis: Elaboration (constant evaluation of a localparam during compilation).

### Testcase (Verilog)
```verilog
module top;
    function automatic [2:0] f;
        input [2:0] i;
        begin
            f[0] = i[0];
            f[3] = i[3];
            f[3:2] = i[3:2];
        end
    endfunction
    localparam [2:0] C = f(3'b110);
    initial $display("C %b", C);
endmodule
```

### Affected_Files (C/C++)
[]