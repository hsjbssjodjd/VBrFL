### Summary
Several SystemVerilog DPI runtime helper functions for open-array element access are untested, indicating missing coverage in the DPI library.

### Description
1. Observed Behavior: Internal code coverage shows multiple DPI helper functions (e.g., svGetArrElemPtr, svGet/Put for bit/logic arrays across 1–3 dimensions and vector elements) in the Verilator DPI runtime library are never executed by existing tests. This implies a coverage gap and unvalidated behavior for open-array element access via DPI.
2. Verilog Feature: SystemVerilog DPI-C with open arrays, including bit and logic element and vector element access.
3. Phase Analysis: VVP Runtime Execution (runtime DPI interaction and array-element get/put helpers).

### Testcase (Verilog)
```verilog
module top;
    import "DPI-C" function void dpi_check(
        input bit   [31:0] bit1d   [],
        input bit   [15:0] bit2d   [][],
        input bit   [7:0]  bit3d   [][][],
        input logic [31:0] logic1d [],
        input logic [15:0] logic2d [][],
        input logic [7:0]  logic3d [][][],
        input bit          bit_s1d [],
        input logic        logic_s2d [][]
    );

    initial begin
        automatic bit   [31:0] b1d [0:3];
        automatic bit   [15:0] b2d [0:2][0:1];
        automatic bit   [7:0]  b3d [0:1][0:1][0:1];

        automatic logic [31:0] l1d [0:3];
        automatic logic [15:0] l2d [0:2][0:1];
        automatic logic [7:0]  l3d [0:1][0:1][0:1];

        automatic bit          bs1d [0:3];
        automatic logic        ls2d [0:2][0:1];

        integer i,j,k;
        for (i = 0; i <= 3; i++) begin
            b1d[i] = i;
            l1d[i] = ~i;
            bs1d[i] = i[0];
        end
        for (i = 0; i <= 2; i++) begin
            for (j = 0; j <= 1; j++) begin
                b2d[i][j] = i*10 + j;
                l2d[i][j] = i*20 + j;
                ls2d[i][j] = (i + j) & 1;
            end
        end
        for (i = 0; i <= 1; i++) begin
            for (j = 0; j <= 1; j++) begin
                for (k = 0; k <= 1; k++) begin
                    b3d[i][j][k] = (i<<2) | (j<<1) | k;
                    l3d[i][j][k] = (i<<3) | (j<<2) | k;
                end
            end
        end

        dpi_check(b1d, b2d, b3d, l1d, l2d, l3d, bs1d, ls2d);
    end
endmodule
```

### Affected_Files (C/C++)
[]