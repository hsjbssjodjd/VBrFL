### Summary
Using $sformat with the same string as both the destination and a format argument produces an empty string instead of the expected value.

### Description
1. Observed Behavior: When calling $sformat where the destination string is also passed as a format argument (e.g., $sformat(s, "%s", s)), the resulting string becomes empty rather than preserving the original contents. This occurs because the C++ runtime clears the output std::string before reading it as an input argument during formatting.
2. Verilog Feature: SystemVerilog $sformat system task with string type and "%s" formatting.
3. Phase Analysis: VVP Runtime Execution (Verilator C++ runtime); the issue is in the generated model’s runtime support function (VL_SFORMAT_X in verilated.cpp), not during parsing or elaboration.

### Testcase (Verilog)
```verilog
module top;
  initial begin
    string s = "foo";
    $sformat(s, "%s", s);
    $display(s);  // Expected: "foo", Actual: ""
  end
endmodule
```

### Affected_Files (C/C++)
["include/verilated.cpp"]