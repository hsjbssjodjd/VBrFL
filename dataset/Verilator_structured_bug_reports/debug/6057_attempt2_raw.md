### Summary
Verilator reports an internal error when passing an element of an interface array to a function that takes a virtual interface argument.

### Description
1. Observed Behavior: Compilation aborts with an internal error: “Broken link in node (or something without maybePointedTo): 'm_varp && !m_varp->brokeExists()'”, with notes pointing to V3Inst.cpp (dearrayAll) and V3Broken.cpp.
2. Verilog Feature: SystemVerilog interface arrays and virtual interfaces, specifically passing an interface array element to a function with an input of a typedef’d virtual interface type defined in a package.
3. Phase Analysis: Elaboration. The error references V3Inst.cpp’s dearrayAll pass, indicating a failure during instance elaboration and AST linking rather than parsing or runtime.

### Testcase (Verilog)
```verilog
interface my_if;
  logic sig;
endinterface

package my_pkg;
  typedef virtual my_if my_vif;
  function void my_func(input my_vif in_vif);
    in_vif.sig = 1'b1;
  endfunction
endpackage

module issue_6057_tb;
  import my_pkg::*;
  my_if sif[2] ();
  initial begin
    my_func(sif[0]);
    my_func(sif[1]);
  end
endmodule
```

### Affected_Files (C/C++)
["V3Inst.cpp", "V3Broken.cpp", "V3Ast__gen_impl.h"]