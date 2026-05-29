### Summary
Icarus Verilog treats multiple input files as a single token stream, allowing a module to span files and suppressing syntax errors that would occur when each file is parsed independently.

### Description
1. Observed Behavior:
   - Two individually invalid Verilog/SystemVerilog files (one starts a module and never closes; the other contains ports/body without a module header) produce no errors when compiled together. The parser effectively concatenates the files, treating the second file as a continuation of the first module.
   - Using the -u option changes behavior and can trigger errors like “default_nettype directives must appear outside module definitions,” indicating altered handling of compilation units and directive scope.
   - This behavior can mask real errors and causes compiler directives (e.g., default_nettype) to bleed across file boundaries or become invalid depending on options.

2. Verilog Feature:
   - SystemVerilog module and port declaration syntax (e.g., input logic, output logic).
   - Compiler directives such as `default_nettype`.
   - Compilation unit/file concatenation semantics.

3. Phase Analysis:
   - Parsing: The issue arises from how the parser treats multiple files as one continuous token stream, allowing a module definition to span files and affecting directive placement and scope.

4. Additional Notes:
   - The user seeks an option equivalent to parsing each file as an independent compilation unit while preserving global directives like default_nettype, to avoid cross-file syntax bleed and directive corruption.

### Testcase (Verilog)
```verilog
// a.v
module a(

// b.v
    input logic d,
    output logic q
);
assign q = d;
endmodule
```

### Affected_Files (C/C++)
[]