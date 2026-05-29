### Summary
Using "new this" inside a SystemVerilog class method incorrectly triggers a type mismatch error during elaboration in Verilator.

### Description
1. Observed Behavior: Verilator reports an error stating that "New-as-copier passed different data type 'CLASSREFDTYPE 'test_class'' then expected 'CLASSREFDTYPE 'test_class''" at the statement "t1 = new this;" even though both types are the same. The code works in other simulators, and a workaround using a temporary variable (assigning "this" to another handle and then calling "new" with that handle) avoids the error.
2. Verilog Feature: SystemVerilog classes and the copy constructor form of "new" that takes an object handle (specifically "new this" within a class method).
3. Phase Analysis: Elaboration/type checking phase. The error is raised by the compiler during semantic analysis rather than during parsing or runtime execution.

### Testcase (Verilog)
```verilog
class test_class;
    integer a;
    function integer f();
        test_class t1;
        t1 = new this;  // Should copy from 'this', but Verilator errors with type mismatch
        return t1.a + 1;
    endfunction
endclass

module top;
    initial begin
        test_class obj = new;
        void'(obj.f());
    end
endmodule
```

### Affected_Files (C/C++)
[]