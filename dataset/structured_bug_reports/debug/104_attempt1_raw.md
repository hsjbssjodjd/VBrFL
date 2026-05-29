### Summary
Icarus Verilog crashes during code generation when a SystemVerilog class task assigns to a hierarchical signal using an absolute path.

### Description
- Observed Behavior: The compiler aborts with an assertion failure during code generation: “ivl: t-dll.cc:299: static ivl_signal_s* dll_target::find_signal(ivl_design_s&, const NetNet*): Assertion `scope' failed.” This occurs when a class task performs an assignment to a signal referenced by its full hierarchical name; the LHS loses its scope information between elaboration and emission, leading to a failed lookup and a core dump.
- Verilog Feature: SystemVerilog class task making an assignment to a module signal via an absolute hierarchical reference (e.g., $root.top.dut.signal or similar).
- Phase Analysis: The failure happens after successful elaboration, during the backend code generation/emission phase (closest category: RTL Optimization), not at VVP runtime.

### Testcase (Verilog)
```verilog
class Writer;
    task write();
        $root.issue_104_tb.u.x = 1'b1; // hierarchical assignment from a class task
    endtask
endclass

module dut;
    logic x;
endmodule

module issue_104_tb;
    dut u();
    Writer w;
    initial begin
        w = new;
        w.write();
    end
endmodule
```

### Affected_Files (C/C++)
["elab_lval.cc", "emit.cc", "t-dll-proc.cc", "t-dll.cc"]