### Summary
Pattern assignment using the SystemVerilog default keyword fails to propagate values to all nested struct members, causing incorrect simulation results.

### Description
- Observed Behavior: Assigning a struct with '{default: 10} sets some nested members to 10 but leaves others (specifically certain B fields) at 0. In the example, DEF.A=10 and DEF.BC1.C/DEF.BC2.C=10, but DEF.BC1.B and DEF.BC2.B are 0 instead of 10.
- Verilog Feature: SystemVerilog aggregate (pattern) assignment to structs using the default keyword, including nested structs (IEEE 1800-2017, Section 10.9.2).
- Phase Analysis: Elaboration. The issue arises from how the compiler elaborates and maps default values in pattern assignments across nested struct fields, not from parsing or runtime execution.

### Testcase (Verilog)
```verilog
module top;
    typedef struct {
        int A;
        struct {
            int B, C;
        } BC1, BC2;
    } T;

    T DEF;

    initial begin
        DEF = '{default:10};
        $display("DEF.A=%0d, DEF.BC1.B=%0d, DEF.BC1.C=%0d, DEF.BC2.B=%0d, DEF.BC2.C=%0d",
                 DEF.A, DEF.BC1.B, DEF.BC1.C, DEF.BC2.B, DEF.BC2.C);
        $finish;
    end
endmodule
```

### Affected_Files (C/C++)
[]