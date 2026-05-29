### Summary
Compiling a SystemVerilog associative array keyed by an enum causes a Verilator compile-time error: "Node has no type."

### Description
1. Observed Behavior: Verilator fails with a compilation error "Node has no type" when an associative array uses an enum type as its key and is accessed or initialized.
2. Verilog Feature: SystemVerilog associative arrays with enum index types; also involves enum typedefs and string values.
3. Phase Analysis: Elaboration/type-checking during compilation (before simulation), not runtime execution.

### Testcase (Verilog)
```verilog
module top;
  typedef enum int { INITIAL, RUNNING } state_t;

  // Associative array keyed by enum type
  string state_names[state_t] = '{
      INITIAL: "INITIAL",
      RUNNING: "RUNNING"
  };

  state_t s;

  initial begin
    s = INITIAL;
    if (state_names[s] != "INITIAL") $fatal(1, "Mismatch");
  end
endmodule
```

### Affected_Files (C/C++)
[]