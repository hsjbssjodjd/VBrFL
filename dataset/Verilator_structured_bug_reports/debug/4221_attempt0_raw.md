### Summary
Verilator incorrectly flags a LATCH warning for a static function’s local variable when the function is conditionally called within an always_comb block.

### Description
1. Observed Behavior: Verilator emits a %Warning-LATCH indicating a latch inferred for the function’s local static variable (e.g., 'toto__Vstatic__res'), claiming not all control paths in the combinational always assign a value, and exits due to the warning. This is a false positive because the function assigns and returns the value unconditionally.
2. Verilog Feature: SystemVerilog always_comb procedural block with a function call; function with static lifetime/local variable and return value.
3. Phase Analysis: Elaboration (static lint/flow analysis performed before code generation or simulation).

### Testcase (Verilog)
```verilog
module top;
    logic [2:0] state;
    logic [31:0] b;

    function logic [31:0] f();
        logic [31:0] res;
        res = 32'd10;
        return res;
    endfunction

    always_comb begin
        b = 32'd0;
        if (state != 3'd2) begin
            b = f();
        end
    end
endmodule
```

### Affected_Files (C/C++)
[]