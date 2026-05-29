### Summary
Icarus Verilog crashes with a segmentation fault during elaboration when evaluating a constant function that performs out-of-bounds array indexing.

### Description
1. Observed Behavior: Compiling the provided design consistently results in a segmentation fault. The crash occurs when the compiler evaluates a constant function that writes to an array using negative indices, leading to out-of-bounds access and a missing bounds check.
2. Verilog Feature: Constant function evaluation in a localparam initialization; array indexing in a function; reg array with negative index accessed inside a for loop.
3. Phase Analysis: Elaboration. The failure happens while evaluating a constant function used to initialize a localparam, prior to simulation or runtime.

### Testcase (Verilog)
```verilog
module test;

function func;
    input x;
    integer i;
    reg [5 - 1:0] c[1:0];
    begin
        for (i = 0; i < 10; i = i + 1)
            c[-i] = 123;
        func = 0;
    end
endfunction

localparam X = func(0);

endmodule
```

### Affected_Files (C/C++)
[]