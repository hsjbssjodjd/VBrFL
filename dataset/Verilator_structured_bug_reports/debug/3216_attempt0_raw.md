### Summary
The SystemVerilog $size system function returns an incorrect value when applied to dynamic string variables, reporting character count instead of total bit count.

### Description
1. Observed Behavior: When $size is called on a SystemVerilog string, it returns the string’s length in characters rather than the expected total number of bits (length multiplied by 8). This leads to incorrect results for size queries on dynamic strings.
2. Verilog Feature: SystemVerilog dynamic string type and the $size system function.
3. Phase Analysis: VVP Runtime Execution, as $size on dynamic strings is evaluated during simulation and depends on the runtime content of the string.

### Testcase (Verilog)
```verilog
module top;
    initial begin
        string s = "abc";
        $display("size=%0d expected=%0d", $size(s), s.len()*8);
        $finish;
    end
endmodule
```

### Affected_Files (C/C++)
[]