### Summary
Using the -f filelist option causes the -j parallel build flag to be ignored, resulting in sequential compilation during Verilator’s build.

### Description
- Observed Behavior: When command-line arguments (including +incdir+, +define+, and file paths) are supplied via the -f filelist, specifying -j 128 does not enable parallel compilation; the build runs sequentially one compilation unit at a time. Supplying the same arguments directly on the command line honors -j 128 and uses multiple threads.
- Verilog Feature: Preprocessor-related usage via +incdir+ and +define+, affecting `include and `ifdef handling; however, the core issue is with command-line filelist processing rather than Verilog semantics.
- Phase Analysis: Elaboration (build/code generation and compilation scheduling). The issue manifests during the generated C++ build step triggered by --cc/--exe/--build, where parallel job scheduling should occur.

### Testcase (Verilog)
```verilog
`ifdef SOMEDEF
`define MSG "SOMEDEF enabled"
`else
`define MSG "SOMEDEF disabled"
`endif

`include "defs.vh"

module leaf_a;
    initial begin end
endmodule

module leaf_b;
    initial begin end
endmodule

module issue_5749_tb;
    leaf_a a();
    leaf_b b();
    initial begin
        $display(`MSG);
    end
endmodule
```

### Affected_Files (C/C++)
[]