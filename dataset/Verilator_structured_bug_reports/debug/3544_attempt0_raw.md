### Summary
Using a case statement with string literals causes Verilator to generate invalid C++ code that fails to compile due to an incorrect comparison between an integer and std::string.

### Description
1. Observed Behavior: Verilator (v4.224 and master) generates C++ code that compares an unsigned long long constant (e.g., 0x666f6fULL derived from "foo") to a std::string in a case statement over a string. This results in a C++ compilation error: no match for operator== between long long unsigned int and std::string.
2. Verilog Feature: Case statement where the case expression and case items are strings, inside a function returning a string.
3. Phase Analysis: Elaboration. The bug occurs during code generation/type lowering, where string literals in case items are incorrectly converted to integral constants instead of std::string comparisons, leading to invalid emitted C++.

### Testcase (Verilog)
```verilog
module top;
  function automatic string f(input string s);
    case (s)
      "foo": return "foo";
      default: return "bar";
    endcase
  endfunction

  initial begin
    $display(f("baz"));
  end
endmodule
```

### Affected_Files (C/C++)
[]