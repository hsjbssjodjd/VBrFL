### Summary
Verilator crashes with a SIGSEGV when a SystemVerilog DPI-exported task that performs an event wait is invoked from a C DPI function due to a generated function signature/type mismatch.

### Description
1. Observed Behavior:
   - The simulation hits a SIGSEGV when a C function (via DPI-C) calls a SystemVerilog exported task that contains an event control (e.g., @(negedge clk)).
   - Removing the event wait from the task avoids the crash.
   - Root cause indicated by the reporter: the generated exported task function uses a coroutine return type (e.g., VlCoroutine) because it suspends, but the corresponding generated callback alias type declares a void return, leading to a signature mismatch and crash when invoked.

2. Verilog Feature:
   - SystemVerilog DPI (import/export), specifically an exported SV task with event control (suspends/yields) called from a C DPI function.
   - Task contains repeat(n) @(negedge clk).

3. Phase Analysis:
   - VVP Runtime Execution

### Testcase (Verilog)
```verilog
module TOP;
    logic clk = 0;

    import "DPI-C" context task tb_c_wait();
    export "DPI-C" task tb_sv_wait;

    task automatic tb_sv_wait(input int n);
        repeat (n) @(negedge clk);  // Suspension triggers coroutine return
    endtask

    // Clock generator
    initial begin
        forever #5 clk = ~clk;
    end

    // Invoke C function which calls back exported SV task
    initial begin
        repeat (10) @(posedge clk);
        tb_c_wait();
        repeat (10) @(posedge clk);
        $finish;
    end
endmodule
```

### Affected_Files (C/C++)
["VTOP__Dpi.h", "VTOP__Syms.h"]