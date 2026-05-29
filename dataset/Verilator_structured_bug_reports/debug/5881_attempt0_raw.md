### Summary
Verilator returns 0 instead of -1 when $fscanf attempts to read at end-of-file, causing incorrect EOF detection during simulation.

### Description
1. Observed Behavior: When reading past the end of a file using $fscanf, Verilator returns 0 rather than the expected -1 for EOF. This leads the testbench to report "Not EOF" and produce an error, whereas other simulators (e.g., VCS) return -1 and the test passes.
2. Verilog Feature: SystemVerilog file I/O system tasks, specifically $fopen and $fscanf with "%s" and "%d" format specifiers, and EOF return semantics.
3. Phase Analysis: VVP Runtime Execution

### Testcase (Verilog)
```verilog
module top;
    int fd, r, idx, cnt;
    reg [8*8:1] fname;
    initial begin
        fd = $fopen("cfg.txt", "r");
        r = $fscanf(fd, "%s", fname);
        r = $fscanf(fd, "%d", idx);
        r = $fscanf(fd, "%d", cnt);
        r = $fscanf(fd, "%s", fname);  // attempt read at EOF
        if (r == -1) $display("EOF"); else $error("Not EOF: r=%0d", r);
    end
endmodule
```

### Affected_Files (C/C++)
[]