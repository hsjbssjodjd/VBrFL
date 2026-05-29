### Summary
Verilator generates invalid C++ for SystemVerilog unpacked structs by emitting an operator!= comparison on a struct, causing a C++ compilation error when combinational logic uses struct fields.

### Description
1. Observed Behavior: The generated C++ fails to compile with an error “no match for ‘operator!=’” when comparing two instances of a C++ struct that represents a SystemVerilog unpacked struct. This occurs in trigger evaluation code (__eval_triggers__act/__stl) where Verilator emits “struct != struct” to detect changes.
2. Verilog Feature: SystemVerilog unpacked struct (typedef struct { logic ...; }) with field-based combinational assignment (always_comb assigning one field based on another) and use of the field in sequential logic (always_ff).
3. Phase Analysis: RTL Optimization (C++ code generation/compilation stage); the failure occurs during compilation of the generated C++ code, not during parsing or runtime.

### Testcase (Verilog)
```verilog
module top(input logic clk, output logic q);
    typedef struct {
        logic overflow2;
        logic next;
    } comb_t;

    comb_t comb;

    always_comb begin
        if (comb.overflow2) begin
            comb.next = 1'b1;
        end else begin
            comb.next = 1'b0;
        end
    end

    always_ff @(posedge clk) begin
        q <= comb.next;
    end
endmodule
```

### Affected_Files (C/C++)
["Vt_unpacked_struct_comb_logic___024root__DepSet_h67077cec__0.cpp", "Vt_unpacked_struct_comb_logic___024root__DepSet_h67077cec__0__Slow.cpp", "Vt_unpacked_struct_comb_logic__ALL.cpp"]