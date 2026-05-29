### Summary
Verilator reports a false “Duplicate declaration of block” error by assigning the same synthesized name to two different unnamed blocks when a function contains both an explicit begin-end block with a declaration and a foreach loop.

### Description
1. Observed Behavior:
- Verilator (--lint-only) emits: “Duplicate declaration of block: 'unnamedblk1'” pointing to the foreach block as the duplicate and the earlier explicit begin-end block as the original.
- Debug logs show the unnamed explicit begin-end block is named “unnamedblk1”, and later the foreach-implied begin block is also named “unnamedblk1”, causing a collision and the error.

2. Verilog Feature:
- SystemVerilog constructs involved:
  - An explicit unnamed begin-end block containing a block-scoped variable declaration.
  - A foreach loop over an array, which implies its own unnamed begin-end block.

3. Phase Analysis:
- Elaboration: The issue appears during name resolution/linking (LinkDot/LinkResolve passes), where synthesized names for unnamed BEGIN blocks are assigned. Multiple visitor passes seem to (re)assign names starting from the same counter, causing collisions.

### Testcase (Verilog)
```verilog
module top;
    function void func();
        int a[2];
        begin
            int t;
        end
        foreach (a[i]) begin
        end
    endfunction
endmodule
```

### Affected_Files (C/C++)
["V3LinkDot.cpp", "V3Ast.cpp", "V3LinkResolve.cpp", "V3LinkLValue.cpp", "V3LinkJump.cpp", "V3LinkInc.cpp", "V3Param.cpp", "V3Dead.cpp", "V3Width.cpp", "V3Const.cpp", "V3Undriven.cpp", "V3AssertPre.cpp", "V3Assert.cpp", "V3LinkLevel.cpp", "V3SplitVar.cpp", "V3Inst.cpp"]