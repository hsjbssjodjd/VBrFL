### Summary
Verilator reports an error and halts when a $readmem file is missing, instead of tolerating it or issuing a warning.

### Description
- Observed Behavior: When executing a $readmem task with a non-existent file, Verilator emits an error and stops: "%Error: syncaddrs.image:0: $readmem file not found". Other tools (e.g., Cadence) tolerate the missing file, often continuing with a warning.
- Verilog Feature: Memory initialization using the $readmemb/$readmemh system tasks (file-based memory loading).
- Phase Analysis: VVP Runtime Execution (the failure occurs during simulation/runtime when the tool attempts to open the specified memory file).

### Testcase (Verilog)
```verilog
module top;
  reg [7:0] mem [0:15];
  initial begin
    // File "missing.mem" does not exist; Verilator errors out.
    $readmemh("missing.mem", mem);
  end
endmodule
```

### Affected_Files (C/C++)
[]