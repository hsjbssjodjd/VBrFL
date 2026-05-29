### Summary
$display with format "%s" prints a space when given an empty string argument, instead of printing nothing.

### Description
1. Observed Behavior: When executing $display(">%s<", ""), Verilator prints "> <" (with a space) instead of "><" (no space). This indicates incorrect handling of empty string formatting for %s, likely due to constant folding or code emission producing a literal with an inserted space, as evidenced by generated C++ VL_WRITEF("> <\n").
2. Verilog Feature: System task $display with %s string format specifier and a constant empty string argument ("").
3. Phase Analysis: Elaboration. The issue arises during compile-time constant folding or code emission of the formatted display string, not at parsing or runtime execution.

### Testcase (Verilog)
```verilog
module top;
    initial begin
        $display(">%s<", "");
        $finish;
    end
endmodule
```

### Affected_Files (C/C++)
["V3EmitCFunc.cpp"]