### Summary
Verilator triggers an internal compiler error when a SystemVerilog class method is declared without an explicit return type and then invoked as a statement, instead of issuing a diagnostic about an unused/non-void function return value.

### Description
1. Observed Behavior:
   - Verilator aborts with an internal error at the call site of a class method:
     - Error: "Internal Error: ... V3Task.cpp:1272: Function not underneath a statement" pointing to the statement `c.call_doit(5);`.
   - This occurs when the class method is declared as `function call_doit(int a);` (no explicit return type), then called as a standalone statement.
   - Instead of a user-facing warning/error (e.g., about a function’s return value not being used or missing return), Verilator crashes.

2. Verilog Feature:
   - SystemVerilog classes and class methods.
   - Functions with implicit return types (no explicit return type specified) and void functions.
   - Using a function call as a standalone statement (task-like usage), particularly problematic if the function is implicitly non-void.

3. Phase Analysis:
   - Elaboration/AST transformation phase (post-parsing). The crash references V3Task.cpp, indicating an internal lowering/analysis stage handling tasks/functions and statement contexts, not a parsing or runtime execution issue.

4. Additional Notes:
   - The code also includes a `function void` in module scope, demonstrating interaction between void-returning functions and class methods, but the core trigger is the method lacking an explicit return type and being used as a statement.

### Testcase (Verilog)
```verilog
module top;
    function void doit(int a);
        $display("doit: %0d", a);
    endfunction

    class proxy_c;
        function call_doit(int a);  // No explicit return type (implicitly non-void)
            doit(a);
        endfunction
    endclass

    initial begin
        automatic proxy_c c = new();
        c.call_doit(5);  // Called as a statement -> triggers internal error
    end
endmodule
```

### Affected_Files (C/C++)
["V3Task.cpp"]