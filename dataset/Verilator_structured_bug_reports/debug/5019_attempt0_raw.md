### Summary
$readmemh fails to load the final value from a hex memory file when the file does not end with a newline, leading to incorrect memory contents.

### Description
1. Observed Behavior: When using $readmemh to initialize a memory array from a hex file that lacks a trailing newline, the last value in the file is not loaded into the target memory. Adding a newline at the end of the file makes the last value load correctly. No warning is emitted when the file is missing the newline.
2. Verilog Feature: The issue involves the $readmemh system task used to read hex-formatted data into a Verilog memory (reg array).
3. Phase Analysis: VVP Runtime Execution (the bug manifests during simulation-time execution of the $readmemh file read, not during compilation or elaboration).

### Testcase (Verilog)
```verilog
module top;
    reg [7:0] mem [0:3];
    initial begin
        $readmemh("rom_image.mem", mem);
        #10;
    end
endmodule
```

### Affected_Files (C/C++)
[]