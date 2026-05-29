### Summary
The compiler reports a syntax error when using a parameter to specify a size cast in an assignment (WIDTH'(expr)), even though the same cast with a numeric constant (e.g., 32'(expr)) is accepted.

### Description
1. Observed Behavior:
   - Compiling a module that uses a parameter in a size cast on the right-hand side of an assignment (WIDTH'(din + 1)) produces a syntax error and a malformed statement error at that line.
   - Replacing the parameter with a numeric constant (e.g., 32'(din + 1)) compiles without error.

2. Verilog Feature:
   - SystemVerilog size/type casting of an expression using the quote syntax on the RHS of an assignment, specifically attempting to use a parameter as the size specifier (WIDTH'(expr)).

3. Phase Analysis:
   - Parsing. The error is a syntax error reported at the source line containing the cast, indicating the parser rejects the parameter in this cast context.

### Testcase (Verilog)
```verilog
module top;
  parameter WIDTH = 32;
  wire  [WIDTH-1:0] din;
  reg   [WIDTH-1:0] dout;
  always @* begin
    dout = WIDTH'(din + 1);
  end
endmodule
```

### Affected_Files (C/C++)
[]