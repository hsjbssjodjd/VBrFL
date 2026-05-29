### Summary
Including the same SystemVerilog package file twice via command file lists causes an internal error (“Broken link in node”) and abort during elaboration when a module header imports that package.

### Description
1. Observed Behavior:
   - Verilator reports a duplicate declaration warning (MODDUP) for a package when the same package source file is listed twice.
   - It then triggers an internal error: “Broken link in node (or something without maybePointedTo)” on a PACKAGEIMPORT node pointing to the PACKAGE, followed by an abort (SIGABRT) under --debug.
   - The stack trace shows failure in BrokenCheckVisitor during final AST checks and link-level processing.

2. Verilog Feature:
   - SystemVerilog package definition and package import.
   - Specifically, a module header using “import pkg::*;” with an optional parameter port list (#(...)).

3. Phase Analysis:
   - Elaboration/AST linking phase (post-parsing), during link-level sorting and broken-link checking (e.g., V3LinkLevel::modSortByLevel and BrokenCheckVisitor). Parsing and preprocessing complete successfully before the failure.

### Testcase (Verilog)
```verilog
package pkg;
endpackage

package pkg;
endpackage

module top import pkg::*; #(
) (
);
endmodule
```

### Affected_Files (C/C++)
["V3ParseImp.cpp", "V3PreShell.cpp", "V3Ast.cpp", "V3AstNodes.h", "V3Ast__gen_visitor.h", "V3Ast.h", "V3Broken.cpp", "V3Error.h", "V3Error.cpp", "V3FileLine.cpp", "V3LinkLevel.cpp", "V3Global.cpp", "V3StatsReport.cpp", "Verilator.cpp"]