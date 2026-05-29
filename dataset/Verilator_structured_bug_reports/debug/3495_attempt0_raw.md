### Summary
Verilator crashes or generates invalid C++ output when using the $dump system task with --output-split-cfuncs, especially in combination with a DPI export.

### Description
1. Observed Behavior:
   - With $dump enabled and output-split-cfuncs, Verilator segfaults due to a null file pointer during code generation.
   - When a DPI export is also present, Verilator emits `_traceDump` code into the middle of the generated DPI C++ code, causing gcc compilation to fail.
2. Verilog Feature:
   - System tasks for dumping (e.g., $dumpfile, $dumpvars).
   - SystemVerilog DPI export.
3. Phase Analysis:
   - Elaboration/code generation phase (the crash occurs during C++ output file handling and misplacement of generated code).

### Testcase (Verilog)
```verilog
module top;
    int a;

    initial begin
        $dumpfile("dump.vcd");
        $dumpvars(0, top);
        a = 0;
        #1 a = 1;
    end

    export "DPI-C" function sv_func;
    function void sv_func(input int x);
        a = x;
    endfunction
endmodule
```

### Affected_Files (C/C++)
[]