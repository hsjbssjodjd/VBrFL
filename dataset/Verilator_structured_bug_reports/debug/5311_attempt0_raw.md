### Summary
Verilator crashes with a SIGSEGV when processing a $display call that uses multiple format specifiers.

### Description
- Observed Behavior: Running Verilator (--cc --debug --gdbbt) on a design triggers a SIGSEGV in WidthVisitor::visit at V3Width.cpp:5072 when handling a formatted $display call; the stack shows a null dereference related to handling format specifiers (missingArgChar) and signed arguments.
- Verilog Feature: Formatted $display system task with multiple format specifiers (e.g., "%d %d") and mismatched arguments.
- Phase Analysis: RTL Optimization (width/bit-size inference pass).

### Testcase (Verilog)
```verilog
module top;
    integer s = -42;
    initial begin
        // Two format specifiers but only one argument
        $display("%d %d", s);
    end
endmodule
```

### Affected_Files (C/C++)
["V3Width.cpp"]