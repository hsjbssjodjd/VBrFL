### Summary
The multithreaded Verilator test t_hier_block_threads_bad.py intermittently succeeds on subsequent runs (when it should fail), unless the obj_vltmt build directory is cleaned, indicating a stale-cache or incremental compilation issue.

### Description
1. Observed Behavior:
   - Running t_hier_block_threads_bad.py with the --vltmt option passes on the first run (i.e., Verilator correctly fails as expected).
   - On subsequent runs without cleaning test_regress/obj_vltmt/t_hier_block_threads_bad/, the test reports: “Exec of verilator ok, but expected to fail,” meaning Verilator unexpectedly succeeds (exit code 0) instead of reporting the anticipated error.
   - Removing the obj_vltmt subdirectory restores the expected behavior (failure), suggesting build artifacts are causing incorrect success due to caching/incremental behavior.

2. Verilog Feature:
   - Hierarchical named blocks and hierarchical references (e.g., referencing variables inside a named begin/end block), in conjunction with Verilator’s multithreading mode (--threads / invoked via --vltmt).

3. Phase Analysis:
   - Elaboration: The expected failure is a compile-time/elaboration check related to hierarchical named blocks under multithreaded code generation. The incorrect success appears to be due to cached artifacts or skip behavior (e.g., --skip-identical) causing Verilator to bypass the elaboration check on subsequent runs.

4. Additional Notes:
   - The reporter suspects interaction between --skip-identical and --hierarchical options.
   - The behavior has existed since the test was introduced (commit fabded95df8c60b20de5e19d2389a6ed32dcaaf6).

### Testcase (Verilog)
```verilog
module Child;
    integer x;
    initial begin : blk
        x = 1;
        #1 x = 2;
    end
endmodule

module Top;
    Child u();
    initial begin
        // Hierarchical reference into a named block within a submodule
        $display("x=%0d", u.blk.x);
    end
endmodule
```

### Affected_Files (C/C++)
[]