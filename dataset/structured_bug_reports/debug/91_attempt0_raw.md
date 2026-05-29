### Summary
The Windows DLL export file ivl.def omits function-scope symbols, causing linkage failures with cocotb due to missing exports.

### Description
1. Observed Behavior: When linking or loading against Icarus Verilog on Windows (e.g., via libtool/dlltool with cocotb), the build or runtime fails with unresolved symbol errors because ivl.def does not export three required symbols: ivl_scope_func_type, ivl_scope_func_signed, and ivl_scope_func_width.
2. Verilog Feature: Function declarations and their metadata (return type, signedness, and width) within scopes.
3. Phase Analysis: VVP Runtime Execution — the issue manifests during dynamic loading and runtime interaction (e.g., VPI/cocotb querying scope/function metadata), not during parsing or elaboration.

### Testcase (Verilog)
```verilog
module top;
    function signed [7:0] f(input [3:0] a);
        f = a;
    endfunction

    initial begin
        $display("f(3) = %0d", f(3));
    end
endmodule
```

### Affected_Files (C/C++)
[]