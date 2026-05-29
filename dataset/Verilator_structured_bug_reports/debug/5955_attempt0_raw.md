### Summary
Verilator crashes or emits invalid C++ when a SystemVerilog streaming concatenation interacts with packed-to-unpacked array conversion, leading to an internal fault or C++ build failure.

### Description
1. Observed Behavior:
   - For certain widths (e.g., LfsrDw = 64), the generated C++ fails to compile with: error: no matching function for call to ‘VL_UNPACK_WW(int, int, VlWide<3>&, VlWide<3>&)’ during the cppbuild stage.
   - For smaller widths (LfsrDw < 64), Verilator stops with “Verilator internal fault, sorry.” before the C++ build stage.
   - Issue is seen in a function similar to revcol within prim_lfsr.sv and is exacerbated when using --trace (to prevent optimization removing the code path).

2. Verilog Feature:
   - SystemVerilog streaming concatenation operator {<<{}} used to stream a packed vector into an unpacked array (packed-to-array conversion).
   - Interaction involves the CvtPackedToArray transformation pass.

3. Phase Analysis:
   - Most likely in RTL Optimization (transformation) due to the CvtPackedToArray pass mishandling streaming concatenation, which either:
     - Generates an invalid backend call leading to a host C++ compilation error (cppbuild), or
     - Triggers an internal fault within Verilator prior to code generation for certain widths.

### Testcase (Verilog)
```verilog
module top;
    parameter int LfsrDw = 64;
    logic [LfsrDw-1:0] packed;
    logic [7:0] arr [LfsrDw/8];

    initial begin
        packed = 64'h0123_4567_89AB_CDEF;
        arr = {<<8{packed}};  // Streaming concatenation into an unpacked byte array
        $display("arr[0]=%0d", arr[0]);
    end
endmodule
```

### Affected_Files (C/C++)
[]