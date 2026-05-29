### Summary
Verilator’s preprocessor removes required whitespace after a token-pasted macro argument, causing a parsing error in a class declaration using extends.

### Description
1. Observed Behavior: When expanding a macro that uses token pasting (``) to form an identifier and then continues with the keyword “extends,” Verilator produces “extension_for_fooextends” with no separating space. This yields a syntax error: “unexpected TYPE-IDENTIFIER, expecting ';'” during parsing.
2. Verilog Feature: SystemVerilog macro expansion with token pasting (``) in a `define, used within a class declaration and the “extends” keyword.
3. Phase Analysis: Parsing. The issue arises during macro preprocessing/lexing leading to malformed tokens that cause a parser error.
4. 

### Testcase (Verilog)
```verilog
module issue_5061_tb;
  class some_class;
  endclass

  `define some_macro(NAME) class extension_for_``NAME`` extends some_class; endclass

  `some_macro(foo)

  initial begin
  end
endmodule
```

### Affected_Files (C/C++)
[]