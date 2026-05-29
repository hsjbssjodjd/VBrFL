### Summary
Verilator generates incorrect C++ for an array-of-struct SystemVerilog port, treating elements as CData and causing a “request for member in non-class type” compile error.

### Description
- Observed Behavior:
  - When compiling the C++ emitted by Verilator, the compiler errors with: “request for member ‘__PVT__BIST’ in ‘vlSelf->Vmod_sram_wrapper::_i_ram_mbist[7]’, which is of non-class type ‘CData’ (unsigned char).”
  - This indicates the generated C++ incorrectly represents an element of an array of structs (i_ram_mbist[7]) as a byte (CData) instead of a struct/class, so member access fails.

- Verilog Feature:
  - SystemVerilog package and typedef struct.
  - Importing the package into a module.
  - A module port declared as an unpacked array of a user-defined struct type.
  - Struct member selection on an array element (e.g., i_ram_mbist[idx].BIST) used in port connections.

- Phase Analysis:
  - Elaboration / Code Generation: The issue arises after parsing, in the type elaboration and C++ emission phase, leading to incorrect C++ types and a compile-time error when building the generated C++.

### Testcase (Verilog)
```verilog
package dft_mbist;
    typedef struct {
        logic        BIST;
        logic [38:0] WEB;
        logic        CEB;
    } t_i_mbist_top_mem;
endpackage

module mem_wrapper (
    input logic bist_0,
    input logic bist_1,
    input logic bist_2
);
endmodule

module top (
    input dft_mbist::t_i_mbist_top_mem i_ram_mbist [7:0]
);
    import dft_mbist::*;
    mem_wrapper u_wrap (
        .bist_0(i_ram_mbist[0].BIST),
        .bist_1(i_ram_mbist[1].BIST),
        .bist_2(i_ram_mbist[2].BIST)
    );
endmodule
```

### Affected_Files (C/C++)
["Vmod_sram_wrapper__DepSet_h01a03603__0__Slow.cpp"]