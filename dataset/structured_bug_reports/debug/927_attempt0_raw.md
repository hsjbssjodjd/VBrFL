### Summary
Icarus Verilog crashes with an assertion failure when an out-of-bounds indexed part-select is assigned to a function’s return variable.

### Description
1. Observed Behavior: The simulator aborts with an assertion failure: "Assertion failed: (val.size() == wid), function of_RET_VEC4, file vthread.cc, line 5475."
2. Verilog Feature: A function with an automatic return vector is partially assigned using an indexed part-select [base+:width], where the selected slice extends beyond the bounds of the function’s return width.
3. Phase Analysis: VVP Runtime Execution. The failure occurs in vthread.cc during runtime execution of the function return handling, not during parsing or elaboration.
4. 

### Testcase (Verilog)
```verilog
module top;
    function automatic [23:0] func;
        input [23:0] in;
        func[21+:7] = in[21+:7]; // out-of-bounds write (bits 21..27 on a 24-bit value)
    endfunction
    initial $display("%b", func(24'h060708));
endmodule
```

### Affected_Files (C/C++)
["vthread.cc"]