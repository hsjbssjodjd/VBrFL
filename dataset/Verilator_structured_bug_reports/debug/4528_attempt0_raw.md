### Summary
Verilator crashes during compilation when an integer is passed to $display using the '%e' format specifier intended for real values.

### Description
1. Observed Behavior:
- The Verilator invocation fails with a generic “Command Failed” error when compiling code that calls $display("error is %e", err) where err is an int.
- No detailed stack trace is provided; the compilation terminates with an error status.

2. Verilog Feature:
- SystemVerilog $display formatting using the '%e' specifier.
- Type conversion from integer to real for formatted output (expected with '%e').

3. Phase Analysis:
- Elaboration/Code Generation: The failure most likely occurs while Verilator analyzes and generates code for $display with mismatched format specifier and argument types, rather than at parsing or runtime.

4. Notes:
- A separate line “rca #(W=4) urca(.a, .b, .s);” also breaks compilation, but this is due to incorrect parameter override syntax in SystemVerilog (should use #(.W(4)) rather than #(W=4)), and is likely unrelated to the crash.

### Testcase (Verilog)
```verilog
module top;
    int err;
    initial begin
        err = 0;
        $display("error is %e", err);
    end
endmodule
```

### Affected_Files (C/C++)
[]