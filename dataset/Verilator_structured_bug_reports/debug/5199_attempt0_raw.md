### Summary
Verilator fails to include sources specified via the -f file list option in the generated hierarchical file list (hierXXX.f/hierMKArgs), causing only command-line files to be recorded.

### Description
1. Observed Behavior: After a change in PR #5124 that removed recording via hblockp->vFileIfNecessary(), the generated hierarchical file list (hierXXX.f/hierMKArgs) only contains files explicitly passed as command-line arguments. All SystemVerilog source files provided through the -f file list (e.g., -f xxx.f) are omitted from the generated hier files.
2. Verilog Feature: Command-line file list handling (-f filelist) for SystemVerilog (.sv) source files.
3. Phase Analysis: Parsing (frontend argument/file discovery stage) — the issue occurs during source file collection prior to parsing/elaboration, affecting the generation of hierarchical file lists.

### Testcase (Verilog)
```verilog
module top;
    logic a;
    initial a = 1'b0;
endmodule
```

### Affected_Files (C/C++)
[]