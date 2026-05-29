### Summary
There is a memory leak during parsing where FileLine::copyOrSameFileLine allocates FileLine objects that are never freed.

### Description
1. Observed Behavior: Running Verilator under Valgrind reports multiple "definitely lost" memory blocks (e.g., 64-byte blocks) allocated via operator new in FileLine::copyOrSameFileLine. These allocations are triggered through the lexer and parser call chain (V3LexerBase::yylex → V3ParseImp::* → yyparse) while reading and tokenizing source files, and the allocated FileLine copies are not destroyed.
2. Verilog Feature: General source file lexing/tokenization and file/line tracking; no specific Verilog construct is required to trigger the issue.
3. Phase Analysis: Parsing (lexing and token pipeline paths: yylex, yyparse, V3ParseImp::token*).

### Testcase (Verilog)
```verilog
module top;
endmodule
```

### Affected_Files (C/C++)
[]