### Summary
DPI-C importing a function that returns a null C-string causes a crash; the importer should treat NULL as an empty string.

### Description
- Observed Behavior: When a DPI-C imported function returns a NULL C-string (e.g., from getenv when an environment variable is not set), Verilator crashes due to attempting to convert or use the NULL pointer as a SystemVerilog string without guarding against NULL.
- Verilog Feature: SystemVerilog DPI-C import of a function returning a string and assignment to a SystemVerilog string.
- Phase Analysis: VVP Runtime Execution

### Testcase (Verilog)
```verilog
import "DPI-C" function string getenvval(input string env_name);

module top;
    string s;
    initial begin
        s = getenvval("RISCV");  // Returns NULL if RISCV is not set -> crash
        $display("s='%s'", s);
    end
endmodule
```

### Affected_Files (C/C++)
[]