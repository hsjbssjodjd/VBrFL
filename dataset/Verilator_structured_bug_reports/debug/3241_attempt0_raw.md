### Summary
The -G command-line parameter override fails to update a module’s parameter when a package imported into the module defines a parameter with the same name, leading to incorrect simulation output.

### Description
- Observed Behavior: When running with -GPARAM_A=1, the simulation prints 0 instead of 1, indicating the module’s parameter was not overridden; the presence of an imported package parameter with the same name appears to block or misdirect the override.
- Verilog Feature: SystemVerilog package import (import pack_a::*), parameter declarations in both a package and a module, and command-line parameter overrides (-G).
- Phase Analysis: Elaboration. The issue likely occurs during elaboration when resolving parameter values and applying command-line overrides in the presence of name collisions between imported package symbols and module-local parameters.

### Testcase (Verilog)
```verilog
package pack_a;
    parameter PARAM_A = 0;
endpackage

import pack_a::*;

module test;
    parameter PARAM_A = 0;
    initial begin
        $display(PARAM_A);
        $finish;
    end
endmodule
```

### Affected_Files (C/C++)
[]