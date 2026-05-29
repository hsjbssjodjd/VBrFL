### Summary
Calling the SystemVerilog enum .name() method inside a fork/join_any context triggers an internal compilation error reporting an unknown variable lifetime.

### Description
1. Observed Behavior: Verilator reports an internal error “V3Fork.cpp:194: Variable's lifetime is unknown” when an enumerated type’s .name() method is invoked in a forked thread. Printing the enum as an integer does not cause the error, and making a local copy does not avoid it.
2. Verilog Feature: SystemVerilog enumerated types and the built-in .name() method, used within a fork/join_any concurrent block.
3. Phase Analysis: Elaboration (compile-time transformation in Verilator, specifically the V3Fork pass handling fork/join lifetimes).

### Testcase (Verilog)
```verilog
module enum_lifetime_bug;
  typedef enum {A, B} e_t;
  e_t x = A;

  initial begin
    fork
      begin
        #1;
      end
      begin
        forever begin
          $error("x name: %s", x.name());  // Using .name() inside forked thread
          #1;
        end
      end
    join_any
  end
endmodule
```

### Affected_Files (C/C++)
["V3Fork.cpp"]