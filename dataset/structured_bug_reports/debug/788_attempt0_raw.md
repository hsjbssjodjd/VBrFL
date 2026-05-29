### Summary
Icarus Verilog incorrectly rejects non-ANSI task argument declarations where a scalar task input is later declared as a vectored reg, producing a compile-time error.

### Description
1. Observed Behavior: The compiler emits an error stating "Scalar port `n` has a vectored net declaration [7:0]" when compiling a task that declares an input argument as a scalar and later specifies its width using a reg declaration. This form is accepted by other simulators.
2. Verilog Feature: Non-ANSI style task argument declaration, specifically declaring task inputs first (implicitly scalar) and then providing a separate vectored reg declaration for the same argument name.
3. Phase Analysis: Elaboration phase (semantic checks after parsing declarations), where width/type consistency of task arguments is validated and incorrectly flagged as an error for this legal style.

### Testcase (Verilog)
```verilog
module test;
    task print_hex;
        input n;
        reg [7:0] n;
        begin
            $display("%h", n);
        end
    endtask

    initial begin
        print_hex(66);
    end
endmodule
```

### Affected_Files (C/C++)
[]