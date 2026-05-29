### Summary
Verilator 4.035 crashes with a segmentation fault and emits compile errors when processing SystemVerilog pre/post increment/decrement (++/--) constructs used in the Ariane project.

### Description
1. Observed Behavior:
   - During make verilate on the Ariane project, Verilator terminates with “Segmentation fault (core dumped) %Error: Command Failed”.
   - Numerous warnings appear prior to the crash, but the critical failure is a segmentation fault during compilation.
   - The issue title indicates the crash is associated with the use of increment/decrement operators (++ and --), leading to both a segmentation fault and compile errors.

2. Verilog Feature:
   - SystemVerilog pre-increment and post-increment/decrement operators (++ and --), particularly when applied to variables and array indices/elements.

3. Phase Analysis:
   - The failure occurs during Verilator’s compile flow (not at runtime), most likely in the Elaboration phase (front-end AST processing or transformation of ++/-- operations), after successful parsing of SystemVerilog syntax and before code generation/simulation.

### Testcase (Verilog)
```verilog
module top;
    logic [7:0] mem [0:3];
    int idx;
    initial begin
        idx = 0;
        mem[0] = 8'h11;
        mem[1] = 8'h22;
        mem[2] = 8'h33;
        mem[3] = 8'h44;
        mem[idx++] = mem[++idx];  // Mix of post-increment and pre-increment on same variable
    end
endmodule
```

### Affected_Files (C/C++)
[]