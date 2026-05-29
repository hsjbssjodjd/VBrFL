### Summary
Verilator triggers an internal error when resolving scope references to classes nested under the SystemVerilog std namespace (e.g., using a std class as a namespace for static members).

### Description
1. Observed Behavior: Verilator aborts with an internal error “Bad package link” during name resolution when a class inside std is used as a namespace (e.g., process::self()). The error shows a CLASSORPACKAGEREF node linked to UNLINKED and points to V3LinkDot.cpp.
2. Verilog Feature: SystemVerilog std namespace and class static member access via the scope resolution operator (::), specifically std::process and similar (e.g., std::mailbox).
3. Phase Analysis: Elaboration (name/link resolution). Parsing succeeds, but the subsequent linking pass (V3LinkDot) fails due to incorrect scope pointer handling from the lexer for std symbols.

### Testcase (Verilog)
```verilog
module top;
  initial begin
    process p;
    p = process::self();
  end
endmodule
```

### Affected_Files (C/C++)
["V3LinkDot.cpp", "V3ParseImp.cpp"]