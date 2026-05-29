### Summary
Verilator incorrectly randomizes arrays of structs: during unconstrained randomization, only the last field in each struct element is assigned non-zero values while earlier fields remain at default (e.g., 0).

### Description
- Observed Behavior: When performing unconstrained randomization on an array of structs with multiple rand fields, only the final field in each struct element is randomized; preceding fields remain unassigned (e.g., always 0). This behavior persists with more than two fields—only the last one is randomized. Examination of the dumped JSON IR suggests that within a foreach node, only the last assignment statement is retained, causing earlier assignments to be dropped.
- Verilog Feature: SystemVerilog unconstrained randomization involving:
  - typedef struct with rand fields
  - array of structs
  - std::randomize over a struct array
- Phase Analysis: Elaboration. The issue likely occurs during the lowering/generation of randomization logic (foreach over struct array elements), where only the last assignment within the foreach node is emitted, indicating an elaboration/code-generation bug rather than parsing or runtime execution.

### Testcase (Verilog)
```verilog
module top;
  typedef struct {
    rand int field_a;
    rand int field_b;
  } simple_struct_t;

  simple_struct_t struct_array[3];

  initial begin
    if (!std::randomize(struct_array)) $fatal(1, "randomize failed");
    foreach (struct_array[i]) $display("i=%0d a=%0d b=%0d", i, struct_array[i].field_a, struct_array[i].field_b);
  end
endmodule
```

### Affected_Files (C/C++)
[]