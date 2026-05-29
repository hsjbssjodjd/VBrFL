### Summary
Icarus Verilog incorrectly serializes fork/join_none within an always @(posedge clk), preventing new triggers until the forked process finishes, leading to wrong simulation results.

### Description
1. Observed Behavior: In a design where an always @(posedge clk) should spawn a new concurrent process on every clock edge using fork/join_none, Icarus Verilog only allows re-triggering after the forked process completes. As a result, far fewer processes are spawned than expected (cnt=9 instead of 90 after 200 time units).
2. Verilog Feature: SystemVerilog fork/join_none inside an always block, event control @(posedge clk), and # delay semantics.
3. Phase Analysis: VVP Runtime Execution. The code parses and elaborates successfully; the error is in the runtime scheduling semantics where join_none should not block the parent always process, but it behaves as if serialized.

### Testcase (Verilog)
```verilog
module top;
    reg clk = 0;
    integer cnt = 0;

    always @(posedge clk) begin
        fork
            begin
                #20;
                cnt = cnt + 1;
            end
        join_none
    end

    initial begin
        #200;
        $display("cnt=%0d", cnt);
        $finish;
    end

    always #1 clk = ~clk;
endmodule
```

### Affected_Files (C/C++)
[]