### Summary
Verilator erroneously reports a BLKANDNBLK error when $readmemh initializes a SystemVerilog associative array that also receives nonblocking assignments, despite similar usage working for normal arrays.

### Description
- Observed Behavior: Compiling SystemVerilog code that calls $readmemh to load an associative array and later updates the same array using nonblocking assignments (<=) triggers the error: “Unsupported: Blocked and non-blocking assignments to same variable.” The diagnostic points to $readmemh as a “blocking assignment” source and the nonblocking update as the conflicting assignment. Equivalent code using a simple unpacked array compiles without this error.
- Verilog Feature: SystemVerilog associative arrays, $readmemh system task for memory initialization, and nonblocking assignments (<=) to array elements.
- Phase Analysis: Elaboration (static analysis/linting during compile), where Verilator checks for mixed blocking/nonblocking assignments and misclassifies $readmemh writes to associative arrays as conflicting with nonblocking assignments.

### Testcase (Verilog)
```verilog
module top;
    parameter DATA_WIDTH = 8;
    parameter ADDR_WIDTH = 4;

    // Associative array keyed by logic vector
    logic [DATA_WIDTH-1:0] mem [logic [ADDR_WIDTH-1:0]];

    logic clk;
    logic [ADDR_WIDTH-1:0] w_addr;
    logic [DATA_WIDTH-1:0] w_data;

    initial begin
        string file = "init.hex";
        $readmemh(file, mem);
    end

    always @(posedge clk) begin
        mem[w_addr] <= w_data;
    end
endmodule
```

### Affected_Files (C/C++)
[]