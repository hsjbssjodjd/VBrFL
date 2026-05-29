### Summary
Verilator misinterprets a SystemVerilog interface task call (with two arguments) as having too many arguments when the interface includes timing/delay constructs, and it can also hit an internal error in trace generation.

### Description
1. Observed Behavior:
   - Verilator reports: “Too many arguments in function call to TASK 'cycle_dr_32'” for a call like `jtag.cycle_dr_32(idcode_read, '0);`, even though the task accepts exactly two arguments.
   - With tracing enabled, Verilator then encounters an internal error: “Expected an interface scope name to have at least one dot” in V3TraceDecl.cpp when an interface instance is present (`jtag_master jtag();`).

2. Verilog Feature:
   - SystemVerilog interfaces with tasks called via hierarchical interface instance (e.g., `jtag.cycle_dr_32(...)`).
   - Use of unsized literal `'0` as an argument.
   - Presence of timing/delay constructs within the interface (e.g., clocking block default delays or delayed assignments) appears to trigger the miscount and trace issue.

3. Phase Analysis:
   - Primary issue (argument count misdiagnosis) most likely occurs during Elaboration (semantic analysis of task calls).
   - The secondary internal error occurs later during trace generation, but the explicit phase to flag is Elaboration.

### Testcase (Verilog)
```verilog
interface jtag_master (input logic clk);
  logic [31:0] ir_stored;

  // Presence of timing/delay constructs inside the interface
  clocking cb @(posedge clk);
    default input #1 output #1;
    input ir_stored;
    output ir_stored;
  endclocking

  task automatic cycle_dr_32(output logic [31:0] data, bit tms_last);
    // Any use that involves the interface and timing can trigger the issue
    cb.ir_stored <= '0;  // output via clocking block (implies delay)
    #1;                  // explicit delay in the interface context
    data = 32'h0;
  endtask
endinterface

module tb_hello_world;
  logic clk = 0;
  always #5 clk = ~clk;

  jtag_master jtag(clk);

  logic [31:0] idcode_read;
  initial begin
    jtag.cycle_dr_32(idcode_read, '0);  // Verilator wrongly reports "too many arguments"
    $finish;
  end
endmodule
```

### Affected_Files (C/C++)
["V3TraceDecl.cpp"]