### Summary
Verilator-generated C++ references an undefined macro (VL_SYSTEM_IN) when lowering a $system call, causing a host C++ compile-time error.

### Description
- Observed Behavior: During the C++ compilation of Verilator output, the build fails with “error: ‘VL_SYSTEM_IN’ was not declared in this scope; did you mean ‘VL_SYSTEM_IW’?” in a generated file, indicating Verilator emitted a call to a non-existent macro for $system handling.
- Verilog Feature: The SystemVerilog system task $system with a non-string (integer/bit-vector) argument.
- Phase Analysis: Elaboration (code generation) phase; the issue arises from incorrect macro selection in emitted C++ code, leading to a compile-time failure before simulation.

### Testcase (Verilog)
```verilog
module testbench;
    int rmCmd;
    initial begin
        rmCmd = 0;
        $system(rmCmd);
    end
endmodule
```

### Affected_Files (C/C++)
["Vtestbench___024root__DepSet_hfc24d085__0.cpp"]