### Summary
Verilator’s VCD tracing produces corrupted value-change records when dumping signals from nested SystemVerilog interfaces, resulting in invalid/concatenated VCD identifiers.

### Description
- Observed Behavior:
  - The generated VCD file contains malformed value-change lines where multiple vector changes are concatenated without required whitespace/newlines (e.g., multiple “b... <id>” sequences joined together).
  - Scalar value changes also appear corrupted (e.g., extra digits prefixed to identifier codes like “001CzD”).
  - GTKWave reports numerous “Unknown VCD identifier” errors at various byte offsets, indicating the VCD writer is emitting invalid identifier codes and/or missing separators.
- Verilog Feature:
  - SystemVerilog interfaces with nested interfaces (“interfaces under interfaces”), with signals inside sub-interfaces being traced.
- Phase Analysis:
  - VVP Runtime Execution (runtime VCD dump generation). The bug manifests in the VCD output produced during simulation/tracing rather than at parse/elaboration time.

### Testcase (Verilog)
```verilog
interface inner_if;
    logic        valid;
    logic [7:0]  data;
endinterface

interface outer_if;
    inner_if ch();  // Nested interface instance
    logic    ready;
endinterface

module dut(outer_if oi, input logic clk);
    always @(posedge clk) begin
        oi.ch.valid <= ~oi.ch.valid;
        oi.ch.data  <= oi.ch.data + 1;
        oi.ready    <= ~oi.ready;
    end
endmodule

module top;
    logic clk = 0;
    always #5 clk = ~clk;

    outer_if oi();

    dut u_dut(.oi(oi), .clk(clk));

    initial begin
        $dumpfile("test.vcd");
        $dumpvars(0, top);

        oi.ch.valid = 0;
        oi.ch.data  = 0;
        oi.ready    = 0;

        repeat (10) @(posedge clk);
        $finish;
    end
endmodule
```

### Affected_Files (C/C++)
[]