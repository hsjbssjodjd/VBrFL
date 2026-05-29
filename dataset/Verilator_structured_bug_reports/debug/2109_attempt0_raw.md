### Summary
Accessing an interface instance via cocotb VPI fails in recent Verilator builds, causing hierarchy lookups to miss the interface under the top module.

### Description
1. Observed Behavior: During a cocotb test, accessing dut.b1.a raises an AttributeError: the top module handle (t) does not contain an object named b1. This indicates the interface instance is not exposed in the VPI hierarchy, preventing retrieval of its signals through cocotb.
2. Verilog Feature: SystemVerilog interface instantiation (interface Bus; ... endinterface) with signals inside the interface and a module-level interface instance (Bus b1();).
3. Phase Analysis: Elaboration. The failure appears to stem from how the simulator constructs and exposes the design hierarchy and objects to VPI during elaboration, resulting in the interface instance not being present in the VPI-accessible scope.

### Testcase (Verilog)
```verilog
interface Bus;
    logic [7:0] a;
endinterface

module t(
    input i_clk
);
    Bus b1();
endmodule
```

### Affected_Files (C/C++)
["gpi_embed.c"]