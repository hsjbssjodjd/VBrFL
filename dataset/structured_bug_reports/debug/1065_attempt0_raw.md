### Summary
VVP runtime initializes undriven nets incorrectly at time zero, leading to wrong simulation values.

### Description
1. Observed Behavior: Undriven nets come up with incorrect initial values during simulation (e.g., appearing as 0 or x instead of z, and tri0/tri1 not honoring their default pull values), causing incorrect simulation results at time zero.
2. Verilog Feature: Net initialization semantics for undriven nets (wire/tri default to z; tri0 defaults to 0; tri1 defaults to 1).
3. Phase Analysis: VVP Runtime Execution.

### Testcase (Verilog)
```verilog
module top;
    wire w;   // undriven wire should be 'z'
    tri0 t0;  // undriven tri0 should be '0'
    tri1 t1;  // undriven tri1 should be '1'

    initial begin
        $display("w=%b t0=%b t1=%b", w, t0, t1);
        if (w !== 1'bz)  $display("BUG: w != z");
        if (t0 !== 1'b0) $display("BUG: t0 != 0");
        if (t1 !== 1'b1) $display("BUG: t1 != 1");
    end
endmodule
```

### Affected_Files (C/C++)
[]