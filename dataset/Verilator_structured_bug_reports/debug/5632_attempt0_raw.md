### Summary
Verilator rejects a SystemVerilog typed mailbox when the type argument is an unpacked array, reporting a missing generic type parameter during compilation.

### Description
- Observed Behavior: Compilation fails with the error “Missing type parameter: 'T'” at a declaration like mailbox #(my_type_t) foo_mbx;, where my_type_t is a typedef to an unpacked array (e.g., int [2**DWIDTH]). The same code compiles if the typedef is changed to a packed array (e.g., a packed 2-D logic array).
- Verilog Feature: SystemVerilog typed mailbox (mailbox#(T)) where T is a typedef of an unpacked array (multi-dimensional array), used within a class/module context.
- Phase Analysis: Elaboration. The logs show failures in Verilator’s linking/parameter-resolution passes (e.g., V3Link*, V3Param) after parsing, indicating a type-parameter binding/type-resolution issue during elaboration rather than a parse error or runtime problem.

### Testcase (Verilog)
```verilog
module top;
    typedef int my_type_t [2][3];  // Unpacked 2-D array type
    mailbox #(my_type_t) mbx;      // Typed mailbox with unpacked array element type
    initial begin
        mbx = new(1);
        $finish;
    end
endmodule
```

### Affected_Files (C/C++)
["V3LinkCells.cpp", "V3LinkLevel.cpp", "V3Ast.cpp", "V3LinkDot.cpp", "V3LinkJump.cpp", "V3LinkInc.cpp", "V3Param.cpp"]