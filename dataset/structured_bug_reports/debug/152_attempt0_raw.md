### Summary
Icarus Verilog crashes with a segmentation fault when parsing a malformed gate primitive instantiation.

### Description
1. Observed Behavior:
   - The compiler crashes with SIGSEGV (EXC_BAD_ACCESS at address 0x8) during compilation.
   - Stack trace shows the crash in pform_makegates, called from VLparse and pform_parse within the ivl frontend.

2. Verilog Feature:
   - Gate primitive instantiation (nand) with incomplete/invalid syntax (missing operand after a comma, followed by another gate instantiation).

3. Phase Analysis:
   - Parsing: The failure occurs in the frontend parsing phase (functions VLparse and pform_parse), specifically while handling gate primitive creation (pform_makegates) in response to a syntax error.

### Testcase (Verilog)
```verilog
module d();
    nand n2(w1,
    nand n1(w2);
endmodule
```

### Affected_Files (C/C++)
[]