### Summary
SystemVerilog interfaces with localparams derived from interface parameters can yield incorrect values across multiple instances, causing later instances to reuse a value computed for the first instance.

### Description
1. Observed Behavior: When an interface defines a localparam based on its parameter (e.g., symbolsPerBeatDivBy2 = symbolsPerBeat/2), accessing that localparam via a submodule for one interface instance causes subsequent instances of the same interface type to incorrectly inherit the previously computed localparam value. This results in mismatches, such as symbolsPerBeat 64 but symbolsPerBeatDivBy2 remaining 8 instead of 32.
2. Verilog Feature: SystemVerilog interfaces, interface parameters, and localparams within interfaces, with hierarchical access from modules.
3. Phase Analysis: Elaboration (constant evaluation and parameter/localparam resolution during instantiation), not parsing or runtime execution.

### Testcase (Verilog)
```verilog
interface intf_t #(parameter int symbolsPerBeat = 16);
    localparam int symbolsPerBeatDivBy2 = symbolsPerBeat / 2;
endinterface

module use_intf (intf_t intf);
    initial begin
        $display("use_intf: symbolsPerBeat %0d, symbolsPerBeatDivBy2 %0d",
                 intf.symbolsPerBeat, intf.symbolsPerBeatDivBy2);
    end
endmodule

module top;
    intf_t #(16) intf();
    intf_t #(64) core_intf();

    use_intf u(intf);

    initial begin
        int mismatch;
        mismatch = (core_intf.symbolsPerBeatDivBy2 != (core_intf.symbolsPerBeat / 2));
        $display("top.intf:       symbolsPerBeat %0d, symbolsPerBeatDivBy2 %0d, mismatch %0d",
                 intf.symbolsPerBeat, intf.symbolsPerBeatDivBy2, 0);
        $display("top.core_intf:  symbolsPerBeat %0d, symbolsPerBeatDivBy2 %0d, mismatch %0d",
                 core_intf.symbolsPerBeat, core_intf.symbolsPerBeatDivBy2, mismatch);
    end
endmodule
```

### Affected_Files (C/C++)
[]