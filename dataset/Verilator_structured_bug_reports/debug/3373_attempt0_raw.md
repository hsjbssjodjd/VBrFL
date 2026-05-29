### Summary
With --debug enabled, Verilator generates preprocessed .vpp files using only the basename of source files, so files with additional dots in their names collide and overwrite each other, resulting in lost content in the debug output.

### Description
1. Observed Behavior: When Verilator is run with --debug, it writes preprocessed contents to obj/*.vpp files. If multiple input files share the same basename but differ by additional dot-separated segments (e.g., foo.dota.v and foo.dotb.v), they both map to the same foo.vpp path, causing overwrites and the final .vpp file to lose portions of the design.
2. Verilog Feature: No specific Verilog construct is involved; this is related to preprocessing/debug output generation and source filename handling.
3. Phase Analysis: Parsing/Preprocessing stage (debug preprocessor dump generation).

### Testcase (Verilog)
```verilog
// File: foo.dota.v
module a;
endmodule

// File: foo.dotb.v
module b;
endmodule
```

### Affected_Files (C/C++)
[]