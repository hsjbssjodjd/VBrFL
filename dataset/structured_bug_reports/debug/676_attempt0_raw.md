### Summary
Simulating a recursive automatic function that uses a return expression causes a vvp assertion failure and abort.

### Description
1. Observed Behavior: The simulator aborts with an assertion failure: "vvp: vthread.cc:3763: void do_join(vthread_t, vthread_t): Assertion `child->parent == thr' failed."
2. Verilog Feature: SystemVerilog automatic recursive function using a return statement with a conditional operator.
3. Phase Analysis: VVP Runtime Execution.

### Testcase (Verilog)
```verilog
module top;

function automatic [15:0] factorial;
  input [15:0] n;
  return (n > 1) ? factorial(n - 1) * n : n;
endfunction

wire [15:0] r4;

assign r4 = factorial(6);

initial begin
  #1;
  $display("factorial 6 = %0d", r4);
end

endmodule
```

### Affected_Files (C/C++)
["vthread.cc"]