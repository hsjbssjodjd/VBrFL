### Summary
Verilator incorrectly compiles a string literal passed to a SystemVerilog function as an unsigned long long constant instead of as a std::string, leading to wrong C++ code generation.

### Description
1. Observed Behavior: When a string literal is passed as an argument to a SystemVerilog class method that expects a string, the generated C++ call uses a numeric constant (e.g., 0x666f6fU for "foo") rather than constructing a std::string. In contrast, passing a string variable generates the correct std::string argument. This indicates incorrect type handling for string literals during code generation.

2. Verilog Feature: SystemVerilog string type, string literals, class methods within a package, and function arguments of type string.

3. Phase Analysis: Elaboration. The issue arises in the type resolution and code generation phase where a string literal is misinterpreted as an integral constant instead of a dynamic string, resulting in incorrect emitted C++.

### Testcase (Verilog)
```verilog
package tjo_p;
    class Tjo;
        function automatic string broken_str_arg(input string some_string);
            return some_string;
        endfunction
    endclass
endpackage

module issue_3547_tb;
    initial begin
        tjo_p::Tjo tc;
        tc = new();
        string bar = "baar";
        $display(tc.broken_str_arg("foo"));
        $display(tc.broken_str_arg(bar));
        $finish;
    end
endmodule
```

### Affected_Files (C/C++)
[]