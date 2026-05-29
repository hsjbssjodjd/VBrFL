### Summary
Verilator falsely reports an error when assigning to a const class member inside a constructor if a prior function call or statement appears before the assignment.

### Description
1. Observed Behavior: When compiling a SystemVerilog class, Verilator emits an error “Assigning to const variable” at the assignment to a const class property inside the constructor if there is a preceding statement (e.g., a function call) in the constructor. Removing the preceding statement makes the code compile, indicating a false positive.
2. Verilog Feature: SystemVerilog classes with const class properties; assignment to a const property within the constructor (new); presence of a function call inside the constructor.
3. Phase Analysis: Elaboration (semantic analysis of class property initialization and const assignment rules), not parsing or runtime.

### Testcase (Verilog)
```verilog
module issue_4098_tb;
  class foo;
    const string s;

    function new();
      begin
        int dummy = some_func();
        s = "foo";
      end
    endfunction

    function int some_func();
      return 0;
    endfunction
  endclass

  initial begin
    foo f = new();
    $finish;
  end
endmodule
```

### Affected_Files (C/C++)
[]