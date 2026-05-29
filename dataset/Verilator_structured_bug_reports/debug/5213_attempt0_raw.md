### Summary
Class type parameter override in a parameterized SystemVerilog class is ignored, leading to incorrect simulation results.

### Description
1. Observed Behavior: Overriding a class parameter type (E) when invoking a static method does not take effect. Despite specifying baz#(bar_e)::print(), the code behaves as if E remained at its default foo_e, printing FOO_0 and FOO_1 instead of BAR_0 and BAR_1.
2. Verilog Feature: SystemVerilog parameterized classes with parameter type, static class methods, and enum methods (.first(), .next(), .name()).
3. Phase Analysis: Elaboration. The issue appears to stem from incorrect binding/substitution of the class type parameter during class specialization, not from parsing or runtime execution.

### Testcase (Verilog)
```verilog
module top;
  typedef enum { FOO_0, FOO_1 } foo_e;
  typedef enum { BAR_0, BAR_1 } bar_e;

  class baz #(parameter type E = foo_e);
    static function void print();
      E enum_item = enum_item.first();
      do begin
        $display("%s", enum_item.name());
        enum_item = enum_item.next();
      end while (enum_item != enum_item.first());
    endfunction
  endclass

  initial begin
    baz#(bar_e)::print();
    $finish;
  end
endmodule
```

### Affected_Files (C/C++)
[]