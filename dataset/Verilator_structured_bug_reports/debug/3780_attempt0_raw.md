### Summary
Verilator v5 changes --lib-create behavior by linking user-provided C++ objects into the generated library only when --exe is used, unlike v4.218, leading to confusion about expected linking semantics and potential regression.

### Description
1. Observed Behavior: When invoking verilator with --lib-create SimTop --exe and user-provided C++ files:
   - v4.218 Makefile target was: libSimTop.so: $(VK_OBJS) $(VK_GLOBAL_OBJS) SimTop.o $(VM_HIER_LIBS)
   - v5.002 Makefile target adds user objects: libSimTop.so: $(VK_OBJS) $(VK_USER_OBJS) $(VK_GLOBAL_OBJS) SimTop.o $(VM_HIER_LIBS)
   Without --exe, both versions omit $(VK_USER_OBJS). The reporter prefers that all specified user C++ files be automatically compiled and linked into the library by verilator.
2. Verilog Feature: Library creation and top module handling via build options (--lib-create, --exe) rather than a specific Verilog syntax; the top module is SimTop.
3. Phase Analysis: Elaboration/code generation phase (build system/Makefile emission), not runtime execution.

### Testcase (Verilog)
```verilog
module SimTop;
    initial $finish;
endmodule
```

### Affected_Files (C/C++)
[]