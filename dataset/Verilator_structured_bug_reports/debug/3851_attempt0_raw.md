### Summary
Verilator crashes with an internal fault when compiling a SystemVerilog unique case statement that enumerates all values of an enum.

### Description
- Observed Behavior: Running Verilator on a module containing a unique case over an enum causes an internal fault ("Verilator internal fault, sorry. Suggest trying --debug --gdbbt") and the compile exits with failure. The crash only occurs when all enum literals are included in the case and the case is marked unique; removing unique or any case item avoids the fault. This regression appears in Verilator v5.004 and current master, but not in v4.2xx.
- Verilog Feature: SystemVerilog enum type and unique case statement.
- Phase Analysis: Elaboration. The error is raised by verilator_bin during model elaboration/checking (prior to C++ compilation or runtime), indicating a failure in the compiler's internal handling of unique case completeness over enums.

### Testcase (Verilog)
```verilog
module top;
    enum logic [2:0] { e0, e1, e2, e3 } EN;
    initial begin
        unique case (EN)
            e0: ;
            e1: ;
            e2: ;
            e3: ;
        endcase
    end
endmodule
```

### Affected_Files (C/C++)
["../obj_vlt/t_enum_case/Vt_enum_case__main.cpp"]