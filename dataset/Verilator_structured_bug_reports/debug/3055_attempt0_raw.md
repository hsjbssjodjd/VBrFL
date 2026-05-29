### Summary
SystemVerilog parameterized type resolution incorrectly changes the bit width of a packed struct during elaboration, leading to mismatched signal widths and incorrect simulation values.

### Description
1. Observed Behavior:
- Signals originating from a packed struct passed via a SystemVerilog “parameter type” unexpectedly change bit width in downstream module instances.
- Expected width is 68 bits, but some signals are elaborated as 98 bits, and even the width of fields like “id” changes.
- The testbench output value becomes incorrect (e.g., expected rdata_o: 0xdeadbeeff457f00e vs. observed rdata_o: 0x6f56df77f).
- This appears as a regression: older versions (e.g., around v4.014) work correctly, whereas newer versions exhibit the width change.

2. Verilog Feature:
- SystemVerilog “parameter type” used to pass a user-defined packed struct (typedef struct packed) through module parameters and submodule instantiations.

3. Phase Analysis:
- Elaboration: The issue is most likely in type resolution and parameter propagation during elaboration, where the effective type width of a parameterized packed struct is incorrectly computed/propagated to submodules.

### Testcase (Verilog)
```verilog
module stream_arbiter_flushable #(parameter type DATA_T = logic [0:0]) (
    input  DATA_T in,
    output DATA_T out
);
    localparam int W = $bits(DATA_T);
    logic [W-1:0] tmp;
    assign tmp = in;   // Pack struct to vector
    assign out = tmp;  // Unpack vector back to struct
    initial $display("stream_arbiter_flushable: W=%0d", W);
endmodule

module stream_arbiter #(parameter type DATA_T = logic [0:0]) (
    input  DATA_T in,
    output DATA_T out
);
    localparam int W = $bits(DATA_T);
    logic [W-1:0] tmp;
    assign tmp = in;
    stream_arbiter_flushable #(.DATA_T(DATA_T)) i_arb (
        .in(in),
        .out(out)
    );
    initial $display("stream_arbiter: W=%0d", W);
endmodule

module top;
    typedef struct packed {
        logic [63:0] aux;
        logic [3:0]  id;
    } axi_meta_t;

    axi_meta_t in_s, out_s;
    logic [$bits(axi_meta_t)-1:0] packed_out;

    stream_arbiter #(.DATA_T(axi_meta_t)) u_arb (
        .in(in_s),
        .out(out_s)
    );

    initial begin
        in_s.aux = 64'hDEADBEEFF457F00E;
        in_s.id  = 4'hE;
        #1;
        packed_out = out_s;
        $display("top: $bits(axi_meta_t)=%0d", $bits(axi_meta_t));
        $display("rdata_o: 0x%h", packed_out);
    end
endmodule
```

### Affected_Files (C/C++)
[]