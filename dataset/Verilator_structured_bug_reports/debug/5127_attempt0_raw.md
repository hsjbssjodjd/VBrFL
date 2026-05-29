### Summary
Verilator’s RTL optimization incorrectly removes a $value$plusargs call in an initial block when its return value is assigned to an unused variable, eliminating the side-effect that writes to a string argument.

### Description
1. Observed Behavior:
   - When compiling with Verilator, a call to $value$plusargs("netdev=%s", devname) is removed because its return value is assigned to a variable that is never read.
   - As a result, the side effect of $value$plusargs (assigning to devname) does not occur, and the plusarg +netdev=... is ignored at runtime.
   - Changing the code to use the return value (e.g., in an if statement) prevents the optimizer from removing the call, and the side effect occurs correctly.

2. Verilog Feature:
   - SystemVerilog initial block.
   - $value$plusargs system function with a side-effecting output argument (%s into a string variable).
   - SystemVerilog string type.

3. Phase Analysis:
   - RTL Optimization: Dead code elimination (or similar optimization) treats $value$plusargs as a pure function and removes the call because its return value is assigned to a dead variable, failing to account for the side effect of writing to the output argument.

### Testcase (Verilog)
```verilog
module top;
    string devname = "";
    int dummy;
    initial begin
        dummy = $value$plusargs("netdev=%s", devname); // Return value unused -> optimizer may drop call
        $display("devname=%s", devname);               // Expected to show plusarg, but remains empty if call removed
    end
endmodule
```

### Affected_Files (C/C++)
[]