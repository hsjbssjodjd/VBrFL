### Summary
Icarus Verilog crashes with an assertion failure when elaborating a SystemVerilog foreach loop over a packed vector.

### Description
1. Observed Behavior: The compiler aborts with an assertion failure “elaborate.cc:4866: failed assertion dims.size() == index_vars_.size()” and core dumps during compilation.
2. Verilog Feature: SystemVerilog foreach loop iterating over a packed vector (reg [N:0]) and accessing elements via the loop index.
3. Phase Analysis: Elaboration.

### Testcase (Verilog)
```verilog
module top;
    reg [4:0] a = 'b0;
    initial begin
        foreach (a[i])
            $display("a[%0d]=%0d", i, a[i]);
    end
endmodule
```

### Affected_Files (C/C++)
["elaborate.cc"]