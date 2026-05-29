### Summary
SystemVerilog compiler crash when a class in one package extends a class from another package imported via wildcard, indicating a package scope resolution issue.

### Description
1. Observed Behavior: The compiler crashes with a segmentation fault during compilation when a class defined in one package extends a base class defined in a different package that is brought into scope via a wildcard import.
2. Verilog Feature: SystemVerilog packages, wildcard import (import pkg::*), classes, and class inheritance across packages.
3. Phase Analysis: Elaboration/compilation phase within the ivl compiler (after preprocessing by ivlpp), likely during name/type resolution across package scopes. Not a parsing or runtime (vvp) issue.

### Testcase (Verilog)
```verilog
package u_lib;
  class uvm_void; endclass
  class uvm_object extends uvm_void; endclass
endpackage : u_lib

package t1_pkg;
  import u_lib::*;
  class drvr extends uvm_object; endclass
endpackage : t1_pkg

module issue_461_tb;
  import t1_pkg::*;
  drvr d;
  initial begin
    $finish;
  end
endmodule
```

### Affected_Files (C/C++)
[]