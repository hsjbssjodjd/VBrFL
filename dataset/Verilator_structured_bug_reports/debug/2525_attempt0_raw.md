### Summary
Verilator incorrectly rejects invoking push_back on a queue field of a class instance accessed via object selection, reporting it as a non-variable LHS.

### Description
- Observed Behavior: When calling the built-in queue method push_back on a queue that is a field of a class object accessed via c2[0].que, Verilator emits a compile-time error: "Unsupported: Non-variable on LHS of built-in method 'push_back'". In contrast, calling non-modifying methods like size() on the same expression works, and calling push_back inside a class task on the same queue also works.
- Verilog Feature: SystemVerilog classes with queue fields (int que[$]) and built-in queue methods (push_back, size), accessed via class instance arrays and member selection (c2[0].que.push_back(...)).
- Phase Analysis: Elaboration/type checking phase of the compiler front-end (prior to simulation), where lvalue/rvalue classification for built-in methods is validated.

### Testcase (Verilog)
```verilog
module top;
  class C;
    int q[$];
  endclass

  C c2[1:0];

  initial begin
    c2[0] = new;
    c2[0].q.push_back(10);  // Error: Non-variable on LHS of built-in method 'push_back'
  end
endmodule
```

### Affected_Files (C/C++)
[]