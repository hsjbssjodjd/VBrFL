### Summary
Verilator crashes during compile-time optimization of $display calls due to a null pointer dereference in the constification pass.

### Description
- Observed Behavior: When compiling with AddressSanitizer, Verilator reports runtime errors about member access on a null AstNodeExpr and then segfaults in ConstVisitor::stmtDisplayDisplay (V3Const.cpp), with a backtrace showing the crash during constification of display statements.
- Verilog Feature: The issue involves the $display system task invocation, particularly cases where the format argument may be absent.
- Phase Analysis: RTL Optimization (AST constant folding/constification during compilation).

### Testcase (Verilog)
```verilog
module top;
    initial begin
        $display();
    end
endmodule
```

### Affected_Files (C/C++)
["V3Ast.cpp", "V3Dead.cpp", "V3Width.cpp", "V3Const.cpp"]