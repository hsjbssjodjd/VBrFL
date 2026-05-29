### Summary
Verilator mis-handles SystemVerilog task ref arguments, causing incorrect simulation results when updating a referenced variable.

### Description
- Observed Behavior: When a task takes a ref argument and assigns to it using a conditional expression, Verilator produces an incorrect value after the second task call. Specifically, after setting a bit to 1 via a task call, a subsequent call with upflag=0 should leave the bit unchanged (remain 1), but Verilator reports it as 0. Other simulators (e.g., VCS 2017.03) produce the correct result (1).
- Verilog Feature: SystemVerilog task with a ref formal argument (pass-by-reference), assignment using the conditional (?:) operator to the ref variable, and scalar bit type.
- Phase Analysis: Elaboration (argument binding/code generation for ref formals), leading to incorrect runtime semantics; not a parsing error or optimization issue.

### Testcase (Verilog)
```verilog
module top;
  task update(ref bit flag, input bit upflag);
    flag = upflag ? 1 : flag;
  endtask

  bit my_flag;

  initial begin
    update(my_flag, 1);
    $display("flag=%0d", my_flag);  // Expected: 1
    update(my_flag, 0);
    $display("flag=%0d", my_flag);  // Expected: 1 (Verilator prints 0)
    $finish;
  end
endmodule
```

### Affected_Files (C/C++)
[]