### Summary
Writes to a large 3-dimensional packed array sometimes ignore the outer dimension index, causing values to be stored in the wrong element during simulation.

### Description
1. Observed Behavior: Assignments targeting a specific element within a 3D packed array (e.g., conveyors[1][...]) are instead written to a different element (e.g., conveyors[0][...]). Changing the declared range direction ([1:0] versus [0:1]) flips which element receives the write. The issue appears intermittently with packed arrays, while equivalent unpacked arrays behave correctly.

2. Verilog Feature: SystemVerilog multi-dimensional packed arrays, including range direction/endian specifications ([1:0] vs [0:1]) and element indexing across multiple packed dimensions.

3. Phase Analysis: VVP Runtime Execution. The code parses and elaborates without errors, but the simulation produces incorrect results, indicating a bug in the generated runtime behavior for multi-dimensional packed array indexing.

### Testcase (Verilog)
```verilog
module top;
    // 3D packed array: 2 (outer) x 4 (middle) of 8-bit elements
    logic [1:0][3:0][7:0] conveyors;

    int sel;

    initial begin
        conveyors = '0;

        sel = 1;
        conveyors[sel][2] = 8'hA1;  // Intended write to conveyors[1][2]

        $display("after write sel=1: conveyors[1][2]=%h conveyors[0][2]=%h",
                 conveyors[1][2], conveyors[0][2]);

        sel = 0;
        conveyors[sel][2] = 8'hB2;  // Intended write to conveyors[0][2]

        $display("after write sel=0: conveyors[1][2]=%h conveyors[0][2]=%h",
                 conveyors[1][2], conveyors[0][2]);
    end
endmodule
```

### Affected_Files (C/C++)
[]