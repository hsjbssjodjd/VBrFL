### Summary
Verilator crashes with an internal error in V3DfgPeephole when optimizing a design that includes a generate-for module instantiation and an intentional out-of-range bit select.

### Description
1. Observed Behavior:
   - Running Verilator (--lint-only) on the provided design first emits a SELRANGE warning for an out-of-range bit select (c[WIDTH+1] on a [WIDTH:0] vector), then aborts with an internal error:
     - “Internal Error: … V3DfgPeephole.cpp:753: OOPS”
   - The internal error disappears if either the generate-for instantiation is removed (leaving only the SELRANGE warning) or the out-of-range index is corrected.

2. Verilog Feature:
   - Use of a parameterized vector (wire [WIDTH:0] c).
   - Out-of-range bit select on a packed vector (c[WIDTH+1]).
   - generate-for loop (genvar) instantiating a submodule and connecting to c[i+1].

3. Phase Analysis:
   - The crash occurs during RTL Optimization, specifically in the DFG optimization/peephole pass, after constant folding and other mid-end passes (per trace: V3DfgOptimizer.cpp -> V3DfgPeephole.cpp).

### Testcase (Verilog)
```verilog
module full_adder (output cout);
endmodule

module serial_adder #(parameter WIDTH = 8) (
    input  cin,
    output cout
);
    wire [WIDTH:0] c;

    generate
        genvar i;
        for (i = 0; i < WIDTH; i = i + 1) begin
            full_adder fa(c[i+1]);
        end
    endgenerate

    assign c[0] = cin;
    assign cout = c[WIDTH+1]; // intentional out-of-range
endmodule
```

### Affected_Files (C/C++)
["V3Const.cpp", "V3Ast.cpp", "V3SplitVar.cpp", "V3Inst.cpp", "V3LinkDot.cpp", "V3Begin.cpp", "V3Tristate.cpp", "V3Unknown.cpp", "V3DfgOptimizer.cpp", "V3DfgPeephole.cpp"]