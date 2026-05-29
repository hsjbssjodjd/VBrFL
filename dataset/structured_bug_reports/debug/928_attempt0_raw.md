### Summary
Icarus Verilog fails to resolve a function from a SystemVerilog package when using wildcard import, causing a name lookup error during elaboration.

### Description
1. Observed Behavior: Compilation fails with the error "No function named `add` found in this context (test)" and reports "1 error(s) during elaboration," despite the package being wildcard-imported.
2. Verilog Feature: SystemVerilog package declarations and wildcard import (import pkg::*), specifically name resolution of functions defined within a package.
3. Phase Analysis: Elaboration. Parsing succeeds, but name binding for the function call from the imported package fails during elaboration, as indicated by the error message.

### Testcase (Verilog)
```verilog
package test_pkt;
    function [3:0] add(input [3:0] a, input [3:0] b);
        add = a + b;
    endfunction
endpackage

import test_pkt::*;

module test;
    reg [3:0] to;
    initial begin
        to = add(4'd1, 4'd2);
        $finish;
    end
endmodule
```

### Affected_Files (C/C++)
[]