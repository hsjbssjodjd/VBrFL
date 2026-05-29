### Summary
Verilator hangs (infinite loop) in the V3Premit pass when an always block both reads from and writes to the same packed struct, using a field of the written struct as the variable index for the write.

### Description
- Observed Behavior: Running Verilator on the provided code produces no diagnostics and generates no C++ output; the tool appears to hang indefinitely (infinite loop). Changing the index expression in the write from referencing the output struct to referencing the input struct avoids the hang.
- Verilog Feature: SystemVerilog packed structs with nested fields; combinational always @* block; procedural assignment to a packed struct field with a variable bit index; the index expression reads from the same packed struct that is also being written in the same block.
- Phase Analysis: The failure occurs during the RTL Optimization phase (specifically within the V3Premit pass), not during parsing or elaboration, leading to an infinite loop in that optimization/analysis stage.

### Testcase (Verilog)
```verilog
typedef struct packed {
    logic [2:0] en;
} liq_t;

typedef struct packed {
    liq_t liq;
} rpv_t;

typedef struct packed {
    logic       enable;
    rpv_t       rpv;
    logic [1:0] sn;
} pv_t;

typedef struct packed {
    pv_t pv;
} ctxt_t;

module top;
    ctxt_t in_ctxt;
    ctxt_t out_ctxt;
    always @* begin
        out_ctxt = in_ctxt;
        if (in_ctxt.pv.enable) begin
            // Read from out_ctxt to form index while writing to out_ctxt
            out_ctxt.pv.rpv.liq.en[out_ctxt.pv.sn] = 1'b0;
        end
    end
endmodule
```

### Affected_Files (C/C++)
[]