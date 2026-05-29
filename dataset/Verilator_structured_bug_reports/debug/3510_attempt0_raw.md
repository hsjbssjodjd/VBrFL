### Summary
Compiling a SystemVerilog struct assignment pattern that mixes a numeric field and a string field triggers an internal error in Verilator.

### Description
1. Observed Behavior:
   - Verilator aborts with an internal error: “Number operation called with non-string argument” at V3Number.cpp:2392 when compiling an assignment pattern that assigns both a numeric value and a string to a struct. The error caret points at the string member initialization (s: "test").

2. Verilog Feature:
   - SystemVerilog typedef struct with a string member.
   - Assignment pattern with named members ('{a: ..., s: ...}).
   - Use of fill literal '1 for a packed logic vector and a string literal for the string field.

3. Phase Analysis:
   - The failure occurs during Elaboration (front-end AST processing/constant folding/type handling), specifically in the number handling code (V3Number), not during Parsing or Runtime execution.

4. Additional Notes:
   - Version reported: Verilator 4.225 (master, v4.224-49-ge0b61cea).
   - Similar to prior issues around string handling but not covered by earlier fixes.

### Testcase (Verilog)
```verilog
module top;
  typedef struct {
    logic [7:0] a;
    string s;
  } test_t;

  test_t x;

  initial begin
    x = '{a: '1, s: "test"};
  end
endmodule
```

### Affected_Files (C/C++)
["V3Number.cpp"]