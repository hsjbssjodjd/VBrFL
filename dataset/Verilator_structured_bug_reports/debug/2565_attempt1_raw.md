### Summary
Verilator triggers an internal error during compilation when calling a method on a package-scoped object if the package is not imported.

### Description
1. Observed Behavior: Compiling a SystemVerilog test where a method is called on an object defined inside a package causes an internal error with the message "Node has no type" from V3Width.cpp, specifically when the package is not imported. Importing the package makes the error disappear and the test passes.
2. Verilog Feature: SystemVerilog packages, package-scoped class object instances, and method calls (e.g., calling convert2string on a class instance stored in a package). The code also uses the string type.
3. Phase Analysis: The failure occurs during the RTL Optimization phase, specifically in the width/type inference pass (V3Width), not during parsing or runtime execution.

### Testcase (Verilog)
```verilog
package lpcm_pkg;
  class Tr;
    function string convert2string();
      return "ok";
    endfunction
  endclass
  Tr tr = new();
endpackage

module issue_2565_tb;
  // import lpcm_pkg::*;  // Importing avoids the internal error
  string s;
  initial begin
    s = tr.convert2string();
  end
endmodule
```

### Affected_Files (C/C++)
["V3Width.cpp"]