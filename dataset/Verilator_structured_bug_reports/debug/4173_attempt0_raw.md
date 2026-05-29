### Summary
Compiling a SystemVerilog design with nested arrays of anonymous unpacked structs causes Verilator to segfault; using --structs-packed avoids the crash but leads to an internal DFG type error elsewhere.

### Description
1. Observed Behavior: Verilator crashes with a segmentation fault when compiling a module that defines a typedef containing nested anonymous unpacked structs with an array field. When run with --structs-packed, the segfault is avoided, but a different internal error occurs: “DfgVertex is not of expected type, but instead has type 'VARPACKED'” pointing to V3Dfg.h:537.
2. Verilog Feature: Nested anonymous unpacked structs with an array of structs (el[1]) and field access within nested structs; interaction with packed vs. unpacked struct handling.
3. Phase Analysis: RTL Optimization (dataflow graph construction/type handling) during compilation.

### Testcase (Verilog)
```verilog
module test2;
    typedef struct {
        struct {
            struct {
                logic [31:0] next;
            } val;
        } el[1];
    } field_combo_t;
    field_combo_t field_combo;
endmodule
```

### Affected_Files (C/C++)
["V3Dfg.h"]