### Summary
Incorrect simulation: $display inside an always @(posedge) block is optimized away and produces no output unless case branches are reduced or a dynamic argument (e.g., $time) is added.

### Description
- Observed Behavior: In Verilator 4.224 on macOS 12.3.1, a $display("I was here") inside a clocked always block does not print when the block includes a case statement with multiple state transitions. The message appears only if some case branches are commented out or if $time is included as an argument to $display, suggesting the $display with a constant string is being removed or not scheduled.
- Verilog Feature: System task $display inside an always @(posedge) block combined with a case statement and nonblocking assignments.
- Phase Analysis: RTL Optimization. The behavior indicates the optimizer/elaboration/code generation path is incorrectly removing or eliding a side-effecting $display when its arguments are constant under certain case structures.

### Testcase (Verilog)
```verilog
module top;
    reg clk = 0;
    statemachine dut(.CLK(clk));
    initial begin
        repeat (12) begin
            #1 clk = ~clk;
        end
        $finish;
    end
endmodule

module statemachine(input CLK);
    reg [2:0] state;
    localparam state_1 = 3'b000;
    localparam state_2 = 3'b001;
    localparam state_3 = 3'b010;
    localparam state_4 = 3'b011;
    localparam state_5 = 3'b100;
    localparam state_6 = 3'b101;

    initial state = state_1;

    always @(posedge CLK) begin
        $display("I was here");
        case (state)
            state_1: state <= state_2;
            state_2: state <= state_3;
            state_3: state <= state_4;
            state_4: state <= state_5;
            state_5: state <= state_6;
            state_6: state <= state_1;
            default: state <= state_1;
        endcase
    end
endmodule
```

### Affected_Files (C/C++)
[]