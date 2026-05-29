### Summary
The vvp runtime ignores the non-interactive options (-n, -N) and enters interactive mode when interrupted with SIGINT (Ctrl-C), instead of terminating as expected.

### Description
1. Observed Behavior:
   - When running a simulation with vvp using -n or -N, pressing Ctrl-C (SIGINT) causes vvp to enter interactive mode rather than exiting/non-interactive behavior. This forces the user to manually type $finish to terminate the simulation, which is a regression from previous behavior.

2. Verilog Feature:
   - No specific Verilog construct is directly involved; the issue pertains to vvp runtime option handling and SIGINT behavior during simulation.

3. Phase Analysis:
   - VVP Runtime Execution

### Testcase (Verilog)
```verilog
module top;
    initial begin
        $display("running");
        forever #1;
    end
endmodule
```

### Affected_Files (C/C++)
[]