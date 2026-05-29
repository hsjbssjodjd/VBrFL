### Summary
Verilator does not terminate the simulation immediately when $finish is called inside an always procedural block, allowing additional statements to execute afterward.

### Description
1. Observed Behavior:
   - When $finish is invoked at the end of an always block that contains event controls (@(posedge clk)), the simulation does not stop immediately. After printing the $finish message, the always block iterates again and executes additional statements (e.g., another $display), which should not occur. Expected behavior is to terminate the simulation immediately upon $finish, with no further user code executing.
2. Verilog Feature:
   - System task: $finish
   - Procedural block: always
   - Event control: @(posedge clk)
3. Phase Analysis:
   - VVP Runtime Execution: The issue arises from runtime scheduling/termination handling (delta-cycle/event processing) where $finish does not abort the current process immediately, allowing further execution within the same time step.

### Testcase (Verilog)
```verilog
module top;
    reg clk = 1'b0;
    always #1 clk = ~clk;

    always begin
        int counter = 0;
        while (counter < 3) begin
            counter += 1;
            $display("running loop %0d", counter);
            @(posedge clk);
        end
        $finish;
    end
endmodule
```

### Affected_Files (C/C++)
[]