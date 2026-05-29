### Summary
Verilator generates a dangling pointer in the C++ wrapper for a DPI-C exported function with an output string, leading to invalid memory access at runtime.

### Description
1. Observed Behavior: The generated C++ wrapper for a DPI-C exported SystemVerilog function with an output string argument assigns the caller’s pointer to c_str() of a local std::string. After the wrapper returns, this pointer becomes invalid (dangling), causing undefined behavior when dereferenced later.
2. Verilog Feature: SystemVerilog DPI-C export of a function using an output string argument.
3. Phase Analysis: VVP Runtime Execution (the issue manifests as incorrect behavior of the generated simulation code at runtime, not during parsing or elaboration).

### Testcase (Verilog)
```verilog
module t;
    function automatic void set_abc(output string s);
        s = "abc";
    endfunction
    export "DPI-C" function set_abc;
endmodule
```

### Affected_Files (C/C++)
[]