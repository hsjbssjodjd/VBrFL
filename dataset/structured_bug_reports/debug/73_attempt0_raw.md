### Summary
Incorrect simulation: tri-state value on a sliced inout bus does not propagate, causing a subrange connection to remain Z while the full bus reflects the driven value.

### Description
1. Observed Behavior: During simulation, when an 8-bit inout bus is driven to a concrete value (e.g., 00000010), the instance connected to the full bus width observes the correct value, but another instance connected to a subrange of that same bus (e.g., BD[3:0]) continues to read all Z (zzzz) instead of the corresponding bits (0010). This regression worked previously and matches expected behavior in Modelsim.
2. Verilog Feature: Tri-state inout nets with multiple drivers, vector subrange (part-select) port connections, and net resolution across sliced connections. The original setup uses VPI (vpi_put_value with inertial delays) to drive the top-level net.
3. Phase Analysis: VVP Runtime Execution. The issue manifests as an incorrect runtime value propagation/resolution across aliased/sliced nets; parsing and elaboration succeed without errors.

### Testcase (Verilog)
```verilog
module bus_to_ip #(parameter W = 8) (
    inout wire [W-1:0] BUS_DATA
);
    assign BUS_DATA = {W{1'bz}};
endmodule

module top;
    wire [7:0] BD;
    reg  [7:0] drv;
    assign BD = drv; // external driver

    bus_to_ip #(4) u1 (.BUS_DATA(BD[3:0]));
    bus_to_ip #(8) u2 (.BUS_DATA(BD));

    initial begin
        drv = 8'bzzzz_zzzz;
        #1000 drv = 8'b0000_0010;
        #500  $display("BUS_IP1 = %b BUS_IP2 = %b @ %0t", u1.BUS_DATA, u2.BUS_DATA, $time);
        #1    $finish;
    end
endmodule
```

### Affected_Files (C/C++)
[]