### Summary
Variable initializers inside SystemVerilog class methods generate incorrect code due to misinterpreted method lifetimes, leading to vvp runtime crashes.

### Description
1. Observed Behavior: When a class method contains a variable initializer (e.g., "int x = 10;"), Icarus Verilog generates broken code that causes the vvp runtime to crash. This stems from improper handling of method lifetimes derived from an optional class lifetime qualifier.
2. Verilog Feature: SystemVerilog classes and class methods, specifically the lifetime semantics (automatic vs static) and variable initialization within methods; distinction between a method with static lifetime (forbidden) and a static class method (allowed).
3. Phase Analysis: Elaboration (incorrect code generation of method-local variable initialization due to lifetime handling), resulting in a crash during VVP Runtime Execution.

### Testcase (Verilog)
```verilog
class C;
  task t;
    int x = 10;
  endtask
endclass

module top;
  C c;
  initial begin
    c = new;
    c.t();
  end
endmodule
```

### Affected_Files (C/C++)
[]