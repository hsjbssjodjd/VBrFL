### Summary
Verilator incorrectly ignores $fwrite calls inside a for-loop within an initial block, resulting in an empty output file instead of the expected data.

### Description
1. Observed Behavior: When opening a file with $fopen and writing within a for-loop using $fwrite in an initial block, Verilator produces a 0-byte file, whereas other simulators (e.g., Icarus Verilog) generate a file with the expected content and size.
2. Verilog Feature: System tasks and functions ($fopen, $fwrite, $fclose), initial procedural block, and for-loop iteration.
3. Phase Analysis: RTL Optimization. The behavior suggests side-effecting $fwrite calls are being optimized away or suppressed during code generation/optimization, likely due to incorrect handling of constant arguments or a mistaken assumption about a null/zero file descriptor at compile time.

### Testcase (Verilog)
```verilog
module top;
    integer f, i;
    initial begin
        f = $fopen("zeros", "wb");
        for (i = 0; i < 1024; i = i + 4)
            $fwrite(f, "%u", 32'd0);
        $fclose(f);
    end
endmodule
```

### Affected_Files (C/C++)
[]