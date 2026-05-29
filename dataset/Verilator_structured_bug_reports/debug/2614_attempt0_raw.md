### Summary
Verilator crashes with an internal error when connecting a module port to an element of an interface array using a modport selection (e.g., AHB_S[2].source).

### Description
- Observed Behavior: During compilation with --debug, Verilator emits an internal error with messages including “Broken link in node (or something without maybePointedTo): m_cellp && !m_cellp->brokeExists()” and references an IFACEREFDTYPE at a port connection like .S(AHB_S[2].source). The tool dumps AST trees and aborts.
- Verilog Feature: SystemVerilog interface arrays with modports, and a dotted modport selection in a port connection (AHB_S[2].source).
- Phase Analysis: Elaboration phase (instance de-arraying and AST transformations), as indicated by the stack traces through V3Inst::dearrayAll, V3SplitVar::splitVariable, and V3Broken diagnostics.

### Testcase (Verilog)
```verilog
interface ahb_slave_intf;
    logic req;
    modport source (input req);
endinterface

module APB_SYS (ahb_slave_intf.source S);
    // No logic needed; presence of port suffices
endmodule

module CM0_SYS;
    ahb_slave_intf AHB_S [3] ();  // Array of interface instances
    APB_SYS uAPB_SYS (
        .S(AHB_S[2].source)      // Modport selection on array element triggers bug
    );
endmodule
```

### Affected_Files (C/C++)
["V3Ast.cpp", "V3SplitVar.cpp", "V3Inst.cpp", "V3Broken.cpp", "V3StatsReport.cpp"]