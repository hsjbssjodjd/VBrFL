### Summary
Compilation type-checking error in the conditional (ternary) operator when combining a parameterized class handle and null.

### Description
1. Observed Behavior: Verilator reports a type mismatch error for the conditional operator, stating "Incompatible types of operands of condition operator: REFDTYPE 'VAL_T' and BASICDTYPE 'logic'." The issue occurs when the true branch returns a parameterized class handle (VAL_T) and the false branch returns null. Using a non-parameterized class type (hardcoded foo) avoids the error.
2. Verilog Feature: SystemVerilog parameterized classes, class handles, the null literal, and the conditional (?:) operator.
3. Phase Analysis: Elaboration (type checking during compilation).

### Testcase (Verilog)
```verilog
module issue_4968_tb;
  class foo;
  endclass

  class wrapper #(type VAL_T = foo);
    VAL_T value;

    static function wrapper#(VAL_T) create();
      wrapper#(VAL_T) w = new();
      w.value = new();
      return w;
    endfunction

    function VAL_T unwrap();
      return value;
    endfunction
  endclass

  function automatic foo test_func(bit sel);
    return sel ? wrapper#(foo)::create().unwrap() : null;
  endfunction

  foo obj;
  initial begin
    obj = test_func(1'b1);
    $display("begin begin begin begin begin");
  end
endmodule
```

### Affected_Files (C/C++)
[]