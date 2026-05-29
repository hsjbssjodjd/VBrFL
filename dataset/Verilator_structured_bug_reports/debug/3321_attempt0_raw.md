### Summary
Verilator incorrectly reports a duplicate declaration error for unnamed begin-end blocks within a SystemVerilog interface, falsely flagging "unnamedblk1" when both an initial block and a foreach block are present.

### Description
1. Observed Behavior:
   - When compiling a SystemVerilog design, Verilator emits errors:
     - "Duplicate declaration of block: 'unnamedblk1'"
     - "Duplicate declaration of CELLINLINE 'unnamedblk1'"
   - The error points to an unlabeled begin-end in a foreach loop as a duplicate of an unlabeled begin-end in an initial block within the same interface.
   - The issue disappears if one of the begin-end blocks is explicitly labeled.

2. Verilog Feature:
   - SystemVerilog interface constructs with procedural blocks:
     - Unlabeled begin-end blocks inside an initial block and a foreach loop within an always_comb block.
     - Foreach iteration over an unpacked array.
   - Features involved: interface, initial, always_comb, foreach, implicit naming of unnamed blocks.

3. Phase Analysis:
   - Elaboration: The bug most likely occurs during elaboration/name resolution where Verilator auto-generates names for unnamed blocks and incorrectly treats two distinct unlabeled blocks as having conflicting identifiers in the same scope.

### Testcase (Verilog)
```verilog
interface Itf;
  bit arr[1];

  initial begin
    $display("init");
  end

  always_comb begin
    foreach (arr[i]) begin
      arr[i] = 1'b0;
    end
  end
endinterface

module top;
  Itf t();
endmodule
```

### Affected_Files (C/C++)
[]