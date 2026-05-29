### Summary
Icarus Verilog crashes with an assertion failure during elaboration when assigning to a part-select of a vector field inside a packed struct (SystemVerilog).

### Description
1. Observed Behavior:
   - Compilation aborts with an assertion failure: "assert_failure.sv:38: assert: elab_lval.cc:1204: failed assertion use_sel == index_component_t::SEL_NONE || use_sel == index_component_t::SEL_BIT".
   - The crash occurs when performing assignments to part-selects (e.g., [14:7], [6:0]) of a vector that is a field within a packed struct. Assignments to single bits or whole vector fields do not trigger the failure.
   - Rewriting the code to assign the entire vector field using a concatenation conditional (avoiding part-selects on the struct field) compiles successfully.

2. Verilog Feature:
   - SystemVerilog packed struct containing a vector field.
   - Procedural assignment to a part-select of that vector field within the struct.

3. Phase Analysis:
   - Elaboration: The failure originates in elab_lval.cc, indicating the issue occurs during elaboration of the left-hand side of assignments (not parsing or runtime).

### Testcase (Verilog)
```verilog
module top;
    typedef struct packed {
        logic [7:0] a;
    } s_t;

    s_t control;

    initial begin
        control.a[7:4] = 4'hA;
    end
endmodule
```

### Affected_Files (C/C++)
["elab_lval.cc"]