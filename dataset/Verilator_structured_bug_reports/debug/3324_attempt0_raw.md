### Summary
Verilator crashes with an assertion “iterateAndNext node has no back” during the inlining pass after a regression introduced by commit 8c58612.

### Description
- Observed Behavior: Verilator hits an internal assertion and segfaults in AstNode::iterateAndNext with the message “iterateAndNext node has no back,” as shown in a stack trace pointing to V3Ast.cpp and V3Inline.cpp. The crash occurs while visiting cells during inlining (InlineIntfRefVisitor) and iterating AST children, indicating a malformed AST node lacking a back pointer.
- Verilog Feature: SystemVerilog interfaces (with modports) passed through module ports and used across module boundaries, which are then subject to module inlining.
- Phase Analysis: RTL Optimization. The failure occurs in the V3Inline pass (InlineIntfRefVisitor during V3Inline::inlineAll), which runs after parsing and elaboration.

### Testcase (Verilog)
```verilog
interface Bus;
    logic [3:0] data;
    modport master (output data);
    modport slave  (input  data);
endinterface

module Bridge(Bus.master m, Bus.slave s);
    // Access interface signals across modports to force interface ref handling during inlining
    assign s.data = m.data;
endmodule

module top;
    Bus b0();
    Bus b1();
    Bridge u_bridge(.m(b0), .s(b1));
endmodule
```

### Affected_Files (C/C++)
["V3Ast.cpp", "V3Ast.h", "V3Inline.cpp", "V3AstNodes.h", "V3Global.h", "Verilator.cpp"]