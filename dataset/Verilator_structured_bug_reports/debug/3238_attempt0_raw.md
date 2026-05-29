### Summary
Verilator’s implementation of the $random system function does not update the provided seed argument, resulting in the same random value being returned on each call.

### Description
1. Observed Behavior: When calling $random(seed) repeatedly in Verilator, the seed variable remains unchanged, and $random returns the same value on every call. In contrast, Icarus Verilog and QuestaSim update the seed on each call, producing different values and showing the seed changing.
2. Verilog Feature: The $random system function with an explicit seed argument.
3. Phase Analysis: VVP Runtime Execution (simulation runtime behavior).

### Testcase (Verilog)
```verilog
module top;
    integer i;
    integer seed;
    integer val;
    initial begin
        seed = 32'h00000011;
        for (i = 0; i < 5; i = i + 1) begin
            val = $random(seed);
            $display("seed=%08h, val=%08h", seed, val);
        end
        $finish;
    end
endmodule
```

### Affected_Files (C/C++)
[]