### Summary
String literals with escape sequences are misinterpreted, causing special characters to be stored as literal backslash-octal text (e.g., "\011") instead of actual control characters, leading to incorrect string contents and lengths.

### Description
1. Observed Behavior: When a SystemVerilog string literal contains special characters (e.g., tab, newline, carriage return, escape) either typed directly or via escapes (\t, \n, \r, \033, \011, etc.), the compiler stores the characters as their octal escape text (e.g., backslash + digits "\011") rather than converting them to the corresponding single-byte control characters. As a result, the string’s length becomes larger than expected and $display shows the literal backslash-encoded sequences instead of the intended control characters. Constructing the same content via concatenation of explicit byte values (e.g., 8'd9) produces the correct result.
2. Verilog Feature: SystemVerilog string type and string literal escape sequences (e.g., \t, \n, \r, and octal \ooo).
3. Phase Analysis: Parsing (lexing/escape decoding of string literals). The incorrect behavior originates during front-end processing of string tokens, before simulation/VVP execution.

### Testcase (Verilog)
```verilog
module top;
  string ok  = {"A", 8'd9, "B", 8'd10};     // Correct: uses explicit byte values
  string bad = "A\tB\n";                    // Bug: escapes stored as "\011" and "\012"
  initial begin
    $display("ok[%0d]:  %s",  $size(ok),  ok);
    $display("bad[%0d]: %s", $size(bad), bad);
  end
endmodule
```

### Affected_Files (C/C++)
[]