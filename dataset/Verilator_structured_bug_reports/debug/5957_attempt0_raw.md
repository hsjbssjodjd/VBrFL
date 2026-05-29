### Summary
Enabling Verilator tracing (--trace or --trace-fst) causes an internal error in V3Expand during compilation, while the same design compiles successfully without tracing.

### Description
- Observed Behavior: Verilator reports an internal error “extending larger thing into smaller?” from V3Expand.cpp when compiling with --trace/--trace-fst. The error pinpoints a line assigning a byte slice from a packed vector to an indexed element of a packed byte array, where the index is computed from an integer loop variable and sliced offset signals. Compilation succeeds when tracing is disabled.
- Verilog Feature: SystemVerilog dynamic indexing of a packed array-of-bytes and a streaming part-select [start +: width] inside an always_comb block, with index arithmetic mixing an integer loop variable and slices of logic vectors.
- Phase Analysis: Elaboration / RTL Optimization (specifically the V3Expand phase in Verilator’s frontend), not parsing or runtime.

### Testcase (Verilog)
```verilog
module top;
    localparam int BYTES = 4;
    logic [BYTES*8-1:0] in_data;
    logic [BYTES-1:0][7:0] w_data;
    logic [7:0] offsets;
    logic [3:0] mst_port_offset;
    logic [3:0] slv_port_offset;
    int b;

    assign mst_port_offset = offsets[3:0];
    assign slv_port_offset = offsets[7:4];

    always_comb begin
        for (b = 0; b < BYTES; b++) begin
            w_data[b + mst_port_offset - slv_port_offset] = in_data[8*b +: 8];
        end
    end
endmodule
```

### Affected_Files (C/C++)
["V3Expand.cpp"]