### Summary
Verilator crashes with an internal error when a public SystemVerilog enum includes a 4-state (don’t-care) enumerator value intended for C++ visibility.

### Description
- Observed Behavior:
  - Running Verilator on a design that declares a typedef enum with an enumerator assigned to 2'b?? and marks the type as public (/*verilator public*/) results in an internal error:
    - “Internal Error: ... V3EmitCConstInit.h:103: 4-state value in constant pool”
  - Without the public attribute, Verilator accepts the code; the error is triggered by making the enum visible to C++.
  - Assigning a raw 2'b?? to the enum variable works in Verilator but is rejected by Vivado; using an enumerator with 2'b?? works in Vivado but triggers the Verilator internal error.

- Verilog Feature:
  - SystemVerilog typedef enum with a packed logic base type.
  - Enumerator value containing 4-state bits (‘?’ as don’t-care).
  - Verilator-specific visibility attribute/comment: /*verilator public*/.

- Phase Analysis:
  - Elaboration/code generation phase (C++ emission). The internal error originates from V3EmitCConstInit while handling constant initializers for public symbols, not during parsing or runtime.

### Testcase (Verilog)
```verilog
package pkg;
  typedef enum logic [1:0] {
    E_DC = 2'b??
  } E_t /*verilator public*/;
endpackage

module top;
  pkg::E_t e;
endmodule
```

### Affected_Files (C/C++)
["V3EmitCConstInit.h", "main.cpp"]