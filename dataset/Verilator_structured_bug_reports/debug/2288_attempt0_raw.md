### Summary
Verilator generates invalid C++ code when a packed signal is connected to an unpacked array port (or vice versa), causing the C++ compilation to fail with pointer vs. integer shift operator errors.

### Description
1. Observed Behavior:
   - After Verilating the design, the C++ compilation fails with errors like “invalid operands to binary expression ('IData*' and 'unsigned int')” at shift operations (>> 7U) in generated files (e.g., Vfft.cpp). This indicates Verilator produced C++ code that attempts to shift a pointer instead of an integer due to a type mismatch.
   - The issue appears after adding specific module instances that involve mismatched packed/unpacked port connections.

2. Verilog Feature:
   - SystemVerilog packed vs. unpacked arrays and port connections (assigning/connecting a packed vector to an unpacked array port or an unpacked array to a packed vector port).

3. Phase Analysis:
   - Elaboration: The bug manifests during Verilator’s elaboration/code generation phase, which emits incorrect C++ types; the failure is then caught by the downstream C++ compiler.

### Testcase (Verilog)
```verilog
module child(input logic [31:0] a, output logic [31:0] y);
    // Using 'a' in a shift makes the generated C++ expect a scalar (IData),
    // but passing an unpacked array causes Verilator to generate a pointer.
    assign y = a >> 7;
endmodule

module top;
    // Unpacked array of 4 bytes (unpacked -> pointer in generated C++).
    logic [7:0] arr [4];
    logic [31:0] y;
    // Mismatched connection: unpacked array connected to a packed scalar port.
    // Verilator should reject this, but instead generates bad C++ (pointer >> 7).
    child u(.a(arr), .y(y));
endmodule
```

### Affected_Files (C/C++)
["Vfft__ALLcls.cpp", "Vfft.cpp"]