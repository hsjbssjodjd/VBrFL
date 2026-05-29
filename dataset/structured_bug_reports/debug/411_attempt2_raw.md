### Summary
Compiler assertion failure occurs when a SystemVerilog class method is defined with an empty function body (i.e., a null statement).

### Description
1. Observed Behavior: Compiling the provided SystemVerilog code triggers an assertion failure: "assert: elaborate.cc:5299: failed assertion statement_". The compiler aborts during processing.
2. Verilog Feature: SystemVerilog class method definitions where the function body is empty (i.e., the function has no statements between the header and endfunction).
3. Phase Analysis: Elaboration. The error references elaborate.cc, indicating the crash happens during the elaboration phase rather than parsing or runtime execution.

### Testcase (Verilog)
```verilog
package p;
  class C;
    function void f();
      ;
    endfunction
  endclass
endpackage

module issue_411_tb;
  import p::*;
  C obj;
  initial begin
    obj = new;
    obj.f();
  end
endmodule
```

### Affected_Files (C/C++)
["elaborate.cc"]