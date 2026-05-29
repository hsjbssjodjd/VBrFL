### Summary
A for-loop with a missing step expression is accepted without error, but the compiled design produces no simulation output when run.

### Description
1. Observed Behavior: When the third (step) expression in a for loop is omitted, Icarus Verilog compiles without reporting any errors, but the resulting vvp executable produces no runtime output (e.g., no $display prints), making the simulation appear to do nothing.
2. Verilog Feature: The issue involves a for statement with an omitted step expression, used within a function (automatic) that is evaluated as a constant expression for a localparam.
3. Phase Analysis: Elaboration. The parser accepts the construct, but handling of the empty step expression during constant function evaluation/elaboration appears incorrect, leading to a faulty or empty generated design that yields no runtime activity.

### Testcase (Verilog)
```verilog
module top;
    function automatic integer f;
        input integer value;
        begin
            for (f = 0; value > 0; ) begin // missing step expression
                if (value == 1) begin
                    f = 0;
                    value = 0;
                end
            end
        end
    endfunction

    localparam LP = f(1); // triggers constant evaluation of the function

    initial begin
        $display("simulation start");
        $finish;
    end
endmodule
```

### Affected_Files (C/C++)
[]