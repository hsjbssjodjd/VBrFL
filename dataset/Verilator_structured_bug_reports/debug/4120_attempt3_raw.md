### Summary
Verilator generates conflicting C++ method signatures for an overridden virtual task when a derived class in a different package adds a wait, causing a C++ compile-time error.

### Description
1. Observed Behavior:
   - Compiling the generated C++ fails with “conflicting return type” for the overridden method: the base class’s task is emitted as returning void, while the derived class’s override returns VlCoroutine due to a wait statement in the override. This mismatch occurs only when the base and derived classes are defined in different packages; placing both in the same package avoids the issue.

2. Verilog Feature:
   - SystemVerilog classes and packages, virtual task declaration/override, and the wait statement inside a virtual task.

3. Phase Analysis:
   - Elaboration: The issue arises during code generation/elaboration of class method overrides, resulting in inconsistent C++ signatures between base and derived classes, which then fails during the subsequent C++ compilation step.

### Testcase (Verilog)
```verilog
package base_pkg;

class base;
  virtual task foo();
  endtask
endclass

endpackage

package drv_pkg;
  import base_pkg::*;
  class derived extends base;
    int field;
    virtual task foo();
      wait (field == 0);
    endtask
  endclass
endpackage

module issue_4120_tb;
  import drv_pkg::*;
  initial begin
    derived d = new;
    d.field = 1;
    fork
      #1 d.field = 0;
    join_none
    d.foo();
    $finish;
  end
endmodule
```

### Affected_Files (C/C++)
["Vclass_bug__Syms.h", "Vclass_bug.cpp", "Vclass_bug__ALL.cpp", "Vclass_bug___024unit__03a__03aderived__Vclpkg.h", "Vclass_bug_test_pkg__03a__03abase__Vclpkg.h"]