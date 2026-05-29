### Summary
Verilator crashes with an assertion failure “iterateAndNext node has no back” during inlining when compiling a design that uses recursive generate-if module instantiation with parameter arithmetic.

### Description
- Observed Behavior: Verilator (4.221 devel) aborts with a SIGSEGV and assertion failure in AstNode::iterateAndNext: “iterateAndNext node has no back,” occurring while running the inlining pass (V3Inline::inlineAll), as shown by the backtrace in V3Ast.cpp and V3Inline.cpp.
- Verilog Feature: Generate-if conditional generation with recursive instantiation of the same module using parameter arithmetic (N/2 and N-N/2), plus localparam and parameterized module instantiation.
- Phase Analysis: RTL Optimization phase (specifically the inlining pass after parsing and elaboration).

### Testcase (Verilog)
```verilog
module a #(parameter N = 5) ();
    generate
        if (N > 1) begin
            a #(.N(N/2))     foo();
            a #(.N(N - N/2)) bar();
        end
    endgenerate
endmodule

module test();
    localparam N = 5;
    a #(.N(N)) foo();
endmodule
```

### Affected_Files (C/C++)
["V3Ast.cpp", "V3Inline.cpp"]