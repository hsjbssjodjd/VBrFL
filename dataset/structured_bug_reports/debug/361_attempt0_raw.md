### Summary
Icarus Verilog incorrectly requires an explicit cast when assigning the return value of a function typed with a typedef enum to a variable of the same typedef enum type.

### Description
1. Observed Behavior: Compiling a SystemVerilog module that defines a typedef enum and a function returning that typedef enum triggers the error "This assignment requires an explicit cast" when assigning the function’s return value to a variable of the same typedef enum type. Replacing the typedef enum type with its base logic vector (e.g., logic [4:0]) avoids the error.
2. Verilog Feature: SystemVerilog typedef enum types, functions returning typedef enum types, and assignments involving enum literals and typedefs.
3. Phase Analysis: The issue occurs during Elaboration (type checking), after successful parsing, when the compiler checks type compatibility for the assignment from a function return to a variable of the same typedef enum type.

### Testcase (Verilog)
```verilog
module top;
  typedef enum logic [4:0] { EXC_A = 0, EXC_B = 1, EXC_C = 2 } exc_code_t;

  function exc_code_t func1(bit inx);
    if (inx) func1 = EXC_C;
    else     func1 = EXC_B;
  endfunction

  exc_code_t exc_code;

  initial begin
    exc_code = func1(1'b1);
  end
endmodule
```

### Affected_Files (C/C++)
[]