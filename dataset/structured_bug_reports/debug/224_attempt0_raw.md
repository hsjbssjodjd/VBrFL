### Summary
SystemVerilog package enum members imported with a wildcard are not bound when used as case item labels, causing elaboration-time binding errors.

### Description
1. Observed Behavior: When using a SystemVerilog package with a typedef enum and importing it via `import pkg::*;`, references to the enum members in a `case` statement fail to bind, producing errors like "Unable to bind wire/reg/memory `PASS_A' in `ALU_bind_error'". The issue disappears if an otherwise unused variable of the enum type is declared and assigned, suggesting the symbols are only resolved when the type is explicitly referenced elsewhere.
2. Verilog Feature: SystemVerilog packages, typedef enum (enumerators), wildcard package import (`import pkg::*;`), and use of enum members as case item labels.
3. Phase Analysis: Elaboration. The errors occur during symbol binding after parsing, as indicated by "error(s) during elaboration" and the nature of the unresolved identifier errors.

### Testcase (Verilog)
```verilog
package P;
  typedef enum logic [1:0] { A0 = 2'b00, A1 = 2'b01 } E;
endpackage

module top(input P::E sel, output logic y);
  import P::*;
  always @* begin
    case (sel)
      A0: y = 1'b0;
      A1: y = 1'b1;
      default: y = 1'b0;
    endcase
  end
endmodule
```

### Affected_Files (C/C++)
[]