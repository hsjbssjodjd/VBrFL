### Summary
Verilator reports a compilation error "Value too wide for 32-bits expected in this context" when evaluating an indexed part-select whose base index is formed by a concatenation that widens beyond 32 bits.

### Description
1. Observed Behavior:
- Verilator fails compilation with the error: "%Error: Value too wide for 32-bits expected in this context 35'h100000990" pointing to the base expression of an indexed part-select.
- The problematic expression is a concatenation-based index: { (WIDTH-12), 3'b0 } - 1, which evaluates to a 35-bit constant due to a 32-bit parameter concatenated with 3 bits.

2. Verilog Feature:
- Indexed part-select with downward select syntax [-: width].
- Concatenation involving a (default 32-bit) untyped parameter expression and a 3-bit literal, producing a >32-bit constant used as the base index.

3. Phase Analysis:
- Elaboration: The error arises during constant folding and width checking of the part-select index expression, not during parsing or runtime execution.

### Testcase (Verilog)
```verilog
module top;
    parameter WIDTH = 320;
    wire [2559:0] pkt_data = {2560{1'b0}};
    wire [15:0] vlan;

    // Base index is a 35-bit constant due to 32-bit param concatenated with 3 bits
    assign vlan = pkt_data[{(WIDTH-12), 3'b0} - 1 -: 16];
endmodule
```

### Affected_Files (C/C++)
[]