### Summary
The $readmemh system task emits an unclear “Standard inconsistency, following 1364-2005” warning when invoked without explicit address range on memories declared with descending indices.

### Description
- Observed Behavior: When calling $readmemh without start/stop indices on a memory declared with a descending address range (left index greater than right), Icarus Verilog prints a vague warning: “Standard inconsistency, following 1364-2005.” The message does not explain what changed, which standard versions differ, or how to resolve the ambiguity.
- Verilog Feature: System task $readmemh and memory array declarations with ascending vs. descending index ranges, and the optional start/stop arguments to $readmemh.
- Phase Analysis: VVP Runtime Execution (the warning originates from the VPI implementation of $readmemh at simulation time, not during parsing or elaboration).

### Testcase (Verilog)
```verilog
module top;
    reg [7:0] mem[512:0];  // descending indices: left > right

    initial begin
        // Triggers the unclear "Standard inconsistency, following 1364-2005" warning
        // because no start/stop range is provided with a descending memory declaration.
        $readmemh("foo.hex", mem);
        $finish;
    end
endmodule
```

### Affected_Files (C/C++)
["vpi/sys_readmem.c"]