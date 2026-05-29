### Summary
Verilator incorrectly simulates nonblocking intra-assignment delays to memory array elements, resulting in the array not being updated when a delayed assignment targets a variable-indexed element.

### Description
1. Observed Behavior: When assigning to an array element using a nonblocking intra-assignment delay (e.g., mem_arr[wr_ptr] <= #0.2 wdata), the memory location is not updated; removing the delay makes the assignment work as expected. No crash occurs, but the simulation yields incorrect results (no write to the array).
2. Verilog Feature: Nonblocking assignment with intra-assignment delay (#... on <=) to an unpacked array element indexed by a variable (e.g., reg [7:0] mem [16]; mem[wr_ptr] <= #delay wdata;).
3. Phase Analysis: VVP Runtime Execution (simulation scheduling/execution of delayed nonblocking assignments), as parsing and elaboration succeed and the issue manifests as incorrect runtime behavior.

### Testcase (Verilog)
```verilog
`timescale 1ns/1ps
module top;
    reg clk = 0;
    always #5 clk = ~clk;  // 10ns period

    reg [7:0] mem [0:15];
    reg [3:0] wr_ptr = 0;
    reg [7:0] wdata = 8'hA5;
    reg wr_en = 0;

    initial begin
        // Perform one write
        wr_en = 1;
        #12 wr_en = 0;
        #50 $display("mem[0]=%0d time=%0t", mem[0], $time);
        $finish;
    end

    // Delayed write to array element using variable index
    always @(posedge clk) begin
        if (wr_en) begin
            $display("Write %0d at ptr %0d time=%0t", wdata, wr_ptr, $time);
            mem[wr_ptr] <= #1 wdata;  // Intra-assignment delay triggers the bug
        end
    end

    // Pointer update also delayed (matches original pattern)
    always @(posedge clk) begin
        wr_ptr <= #1 wr_ptr + wr_en;
    end
endmodule
```

### Affected_Files (C/C++)
[]