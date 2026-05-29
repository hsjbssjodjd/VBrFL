### Summary
Icarus Verilog crashes with an assertion failure when using an indexed part-select ([base+:width]) on a 2D packed array.

### Description
- Observed Behavior: Compilation aborts with an assertion failure: "netlist.cc:822: failed assertion indices.size()+1 == packed_dims().size()".
- Verilog Feature: SystemVerilog 2D packed arrays combined with indexed part-select syntax ([base+:width]), e.g., arr[2+:2].
- Phase Analysis: Elaboration phase (netlist construction), as indicated by the assertion originating from netlist.cc.

### Testcase (Verilog)
```verilog
module top;
    wire [3:0][2:0] arr;
    assign arr[2+:2] = 1;
endmodule
```

### Affected_Files (C/C++)
["netlist.cc"]