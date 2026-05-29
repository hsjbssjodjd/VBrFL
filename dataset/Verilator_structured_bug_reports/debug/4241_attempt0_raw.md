### Summary
Comparing an unpacked sub-structure in SystemVerilog generates invalid C++ code (bitwise AND with a struct), causing a host compiler error.

### Description
- Observed Behavior: When compiling a module that compares two identical unpacked sub-structures (s1.sub != s2.sub), Verilator emits C++ code that applies a bitwise AND with 1U to a struct object (e.g., “1U & vlSelf->...__sub”). This results in a C++ compilation error: “no match for ‘operator&’ (operand types are ‘unsigned int’ and ‘Vtest2___struct4’).”
- Verilog Feature: SystemVerilog unpacked struct with a nested sub-structure, and inequality comparison of the sub-structure.
- Phase Analysis: Elaboration (code generation). The error arises in the generated C++ during compilation, not during parsing or runtime simulation.

### Testcase (Verilog)
```verilog
module top;
    typedef struct {
        struct {
            logic m0;
            logic [3:0] m1;
            logic m2;
        } sub;
    } struct_t;

    struct_t s1, s2;

    assign {s1.sub.m0, s1.sub.m1, s1.sub.m2} = {1'b0, 4'h5, 1'b1};
    assign {s2.sub.m0, s2.sub.m1, s2.sub.m2} = {1'b0, 4'h5, 1'b1};

    initial begin
        if (s1.sub != s2.sub) $fatal();
        else $finish();
    end
endmodule
```

### Affected_Files (C/C++)
["Vtest2___024root__DepSet_hef21559d__0__Slow.cpp", "/tools/work/SoCMake-Ibex/deps/_deps/verisc/open/verilator-106965270/share/verilator/include/verilatedos.h"]