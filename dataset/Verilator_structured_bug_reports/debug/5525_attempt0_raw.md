### Summary
Verilator misiterates SystemVerilog foreach with multiple indices over queues and dynamic arrays, using the outer dimension’s size as the bound for inner indices and causing incomplete traversal.

### Description
- Observed Behavior: When using the multi-index form foreach[i, j] over a queue or dynamic array of arrays, the iteration over the inner dimension is incorrectly bounded by the size of the outer dimension. This results in missing iterations for rows whose lengths exceed the outer dimension length. In contrast, using nested foreach loops (foreach(arr[i]) foreach(arr[i][j])) correctly traverses all elements. For unpacked static arrays, foreach[i, j] behaves correctly.
- Verilog Feature: SystemVerilog foreach loop with multiple indices applied to queues (int q[$][$]) and dynamic arrays (int dyn_arr[][]).
- Phase Analysis: Elaboration. The bug likely originates in the compile-time lowering of the multi-index foreach into nested loops with incorrect per-dimension bounds for variable-sized dimensions.

### Testcase (Verilog)
```verilog
module top;
    int q[$][$];

    initial begin
        q = '{ '{1,2,3}, '{4,5,6,0,10}, '{6,7,8,9} };

        $display("Nested foreach:");
        foreach (q[i]) begin
            foreach (q[i][j]) begin
                $display("i=%0d j=%0d", i, j);
            end
        end

        $display("--- foreach(i,j):");
        foreach (q[i, j]) begin
            $display("i=%0d j=%0d", i, j);
        end

        $finish;
    end
endmodule
```

### Affected_Files (C/C++)
[]