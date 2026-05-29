### Summary
The tool lacks a command-line switch to read a file listing signals (with wildcard patterns) to mark them as public-flat-rw (and optionally flat/rw/clk), preventing bulk exposure of hierarchical signals.

### Description
1. Observed Behavior: There is no existing option to specify a file containing hierarchical signal names or wildcard patterns to automatically mark those signals as public-flat-rw (and possibly other attributes like flat/rw/clk). Users must manually annotate signals, and cannot conveniently expose multiple signals via a file, including handling whitespace-separated entries.
2. Verilog Feature: Verilator-specific public signal exposure attributes (e.g., public_flat_rw) applied to hierarchical signal names; hierarchical instance paths and wildcard/glob patterns across module instances.
3. Phase Analysis: Elaboration. The feature affects how hierarchical symbols are selected and exposed in the generated model API during elaboration and code generation, not during runtime execution.

### Testcase (Verilog)
```verilog
module m0;
    wire A;
    assign A = 1'b0;
endmodule

module m1;
    reg r;
    initial r = 0;
endmodule

module u_top;
    m0 inst_0();
    m1 inst_1();
endmodule

module issue_1514_tb;
    u_top toplevel_inst();
    initial begin
        $finish;
    end
endmodule
```

### Affected_Files (C/C++)
[]