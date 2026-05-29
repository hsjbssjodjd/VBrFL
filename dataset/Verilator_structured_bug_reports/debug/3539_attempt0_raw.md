### Summary
Verilator’s --lib-create generates a SystemVerilog DPI wrapper that incorrectly widens vector ports by ignoring the declared non-zero LSB index, resulting in mismatched port widths.

### Description
- Observed Behavior: When running verilator --lib-create to produce a DPI library wrapper, an input port declared with a non-zero-based range (e.g., input logic [7:4] a) is emitted in the generated wrapper (obj_dir/testlib.sv) as [7:0], effectively doubling the width and ignoring the original LSB index. Example: source has input logic [7:4] a; wrapper shows input logic [7:0] a.
- Verilog Feature: SystemVerilog port declarations with packed ranges where the LSB is not zero (msb:lsb with lsb != 0), including logic vector types in module ports.
- Phase Analysis: Elaboration/Code Generation phase. The source parses correctly, but the generated wrapper (produced by --lib-create) misrepresents the port range, indicating the fault lies in wrapper emission during elaboration/code generation rather than parsing or runtime.

### Testcase (Verilog)
```verilog
module test (
    input  logic [7:4] a,
    output logic [3:0] b
);
    assign b = ~a;
endmodule
```

### Affected_Files (C/C++)
[]