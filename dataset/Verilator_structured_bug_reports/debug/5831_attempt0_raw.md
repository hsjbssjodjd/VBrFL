### Summary
Verilator incorrectly rejects calling the SystemVerilog rand_mode() method when its return value is cast to bit, reporting a type error instead of allowing access to the rand_mode value.

### Description
1. Observed Behavior: Using the property-like access x = variable.rand_mode works, but calling the method x = variable.rand_mode() fails. Specifically, casting the method call result with bit'(y.rand_mode()) produces the error: "Unsupported: static cast to 'bit' from 'VOIDDTYPE'", implying the call is incorrectly typed as void.
2. Verilog Feature: SystemVerilog classes with rand variables and the built-in rand_mode() method for getting the randomization mode, combined with a static cast (bit'(…)).
3. Phase Analysis: Elaboration/type-checking phase. The code parses, but during semantic analysis of the cast expression, the method call is treated as returning void, causing the cast/type error.
4. No reproduction steps required.

### Testcase (Verilog)
```verilog
class Bar;
endclass

class Qux extends Bar;
  rand int y;
  function bit get_rand_mode();
    return bit'(y.rand_mode());
  endfunction
endclass

module top;
  initial begin
    Qux q = new();
    bit b;
    b = q.get_rand_mode();
  end
endmodule
```

### Affected_Files (C/C++)
[]