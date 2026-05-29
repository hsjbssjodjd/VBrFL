### Summary
Verilator crashes with a segmentation fault at runtime when executing $fwrite after commit e24197f, likely due to recursive or nested display/formatting behavior.

### Description
1. Observed Behavior: The simulation intermittently or consistently (depending on OS) crashes with a segmentation fault when executing $fwrite. The issue is a regression introduced after commit e24197f; it does not occur on commit 63db60f and still exists on the latest master. On macOS the crash is deterministic; on Ubuntu it is intermittent (~70% failure rate).
2. Verilog Feature: System tasks for formatted output, specifically $fwrite (and likely nested/recursive formatting via $sformatf or related display functionality).
3. Phase Analysis: VVP Runtime Execution (Verilator’s generated C++ model runtime), as the crash occurs during simulation when the $fwrite system task executes.

### Testcase (Verilog)
```verilog
module top;
    integer fd;

    function string inner_fmt(int i);
        inner_fmt = $sformatf("inner=%0d", i);  // Nested formatting
    endfunction

    initial begin
        fd = $fopen("out.txt", "w");
        if (fd == 0) $fatal(1, "failed to open file");
        // Potentially re-entrant/nested display: $fwrite with $sformatf argument
        for (int i = 0; i < 4; i++) begin
            $fwrite(fd, "outer=%0d %s\n", i, inner_fmt(i));
        end
        $fclose(fd);
        $finish;
    end
endmodule
```

### Affected_Files (C/C++)
[]