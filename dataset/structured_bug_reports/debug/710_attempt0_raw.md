### Summary
With SystemVerilog enabled (-g2012), running a design that calls $dumpvars produces a spurious VCD warning about the $unit package being non-dumpable, even when $unit contains no declarations.

### Description
1. Observed Behavior: When the compiled simulation is executed, it prints “VCD warning: $dumpvars: Package ($unit) is not dumpable with VCD.” despite successfully generating a readable VCD file. The warning does not occur if -g2012 is omitted.
2. Verilog Feature: SystemVerilog’s implicit $unit package scope and the $dumpvars system task used for VCD waveform dumping.
3. Phase Analysis: VVP Runtime Execution (the warning is emitted during runtime when $dumpvars initializes VCD dumping).

### Testcase (Verilog)
```verilog
module m;
  logic s;
  initial begin
    $dumpfile("signals.vcd");
    $dumpvars();
    s = 1;
  end
endmodule
```

### Affected_Files (C/C++)
[]