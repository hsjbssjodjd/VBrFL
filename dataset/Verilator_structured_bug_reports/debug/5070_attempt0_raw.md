### Summary
$readmemb file parsing fails under +verilator+rand+reset, misinterpreting binary 'x' entries as hex and producing an error.

### Description
1. Observed Behavior: When the simulation is run with +verilator+rand+reset (e.g., +1 or +2), reading a memory file via $readmemb that contains the binary unknown 'x' causes an error: "$readmemb (binary) file contains hex characters". Without the rand reset option, the same file is accepted. This indicates the rand reset feature interferes with $readmemb’s binary parsing by altering or misclassifying 'x' entries.
2. Verilog Feature: The $readmemb system task for file-based memory initialization, specifically handling of 'x' (unknown) values in binary format.
3. Phase Analysis: VVP Runtime Execution (simulation runtime where system tasks such as $readmemb are executed).

### Testcase (Verilog)
```verilog
module top;
    reg [0:0] mem [0:0];
    initial begin
        $readmemb("x.memb", mem);
        $finish;
    end
endmodule
```

### Affected_Files (C/C++)
[]