### Summary
Coverage counters are not incremented when a combinational case statement is optimized into a ConstPool (table) lookup, resulting in missing coverage updates.

### Description
1. Observed Behavior: Verilator inserts coverage points for a combinational case block, but the generated C++ does not increment the corresponding coverage counters during execution. The logic for the case block is optimized into a ConstPool (lookup table) access, and no coverage increment statements are emitted when the table is evaluated, leaving coverage counts at zero despite exercising the logic.
2. Verilog Feature: SystemVerilog always_comb block with a case statement, including conditional operator (?:) and reduction OR (|).
3. Phase Analysis: RTL Optimization.

### Testcase (Verilog)
```verilog
module top;
    typedef enum logic [1:0] { IDLE=2'd0, START=2'd1, DATA=2'd2, STOP=2'd3 } state_t;
    logic enterStart;
    logic [3:0] writeCount;
    state_t curState, nextState;

    always_comb begin
        case (curState)
            IDLE:  nextState = enterStart ? START : curState;
            START: nextState = DATA;
            DATA:  nextState = |writeCount ? curState : STOP;
            STOP:  nextState = enterStart ? START : IDLE;
        endcase
    end
endmodule
```

### Affected_Files (C/C++)
[]