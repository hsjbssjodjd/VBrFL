### Summary
Compilation error occurs when assigning $fopen result to an element of an integer array; descriptors are restricted to simple variables.

### Description
1. Observed Behavior: The compiler emits an UNSUPPORTED error stating that $fopen/$fclose/$f* descriptor must be a simple variable when the $fopen result is assigned to an array element (e.g., f[0]).
2. Verilog Feature: SystemVerilog unpacked array of integers used to store file descriptors, with system task $fopen for file handling.
3. Phase Analysis: Elaboration phase (post-parsing semantic checks) rejects the use of system file descriptor tasks with non-simple variables (array elements).

### Testcase (Verilog)
```verilog
module test;
    integer f [1:0];
    initial begin
        f[0] = $fopen("test.txt", "r");
    end
endmodule
```

### Affected_Files (C/C++)
[]