### Summary
Verilator prints incorrect values for real fields inside structs when using $sformatf with %p, and also warns that real literals in struct assignment patterns are converted to int.

### Description
1. Observed Behavior:
   - When formatting a struct containing a real field using $sformatf("%p", s), the real field is printed as a large integer-like value (e.g., 140729929255072) instead of the real number.
   - Additionally, a positional assignment pattern to a struct with a real field (e.g., '{1, 2.2}) triggers a warning that the real literal will be converted to an int.

2. Verilog Feature:
   - SystemVerilog formatting with $sformatf and the %p assignment-pattern formatter for aggregates (structs).
   - SystemVerilog structs with mixed types (int and real) and assignment patterns (both named and positional).

3. Phase Analysis:
   - The incorrect printed value for %p most likely occurs during VVP Runtime Execution (simulation runtime formatting of structured values).
   - The warning about converting 2.2 (real) to int likely occurs during Elaboration (type checking and assignment pattern resolution).

### Testcase (Verilog)
```verilog
typedef struct {
    int  f1;
    real f2;
} simple_struct_t;

module top;
    simple_struct_t s1 = '{1, 2.2};  // May warn: real converted to int
    string p;
    initial begin
        s1 = '{f1: 1, f2: 2.2};
        p = $sformatf("%p", s1);
        $display("p=%s", p);
    end
endmodule
```

### Affected_Files (C/C++)
[]